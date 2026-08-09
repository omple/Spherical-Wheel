
import sys
from pathlib import Path

import cv2
import numpy as np
import toml

class Camera:
    @staticmethod
    def load_calibration(path):
        data = np.load(path)
        if 'camera_matrix' in data:
            mtx = data['camera_matrix']
        else:
            raise KeyError('camera matrix not found in calibration file')

        if 'dist_coeff' in data:
            dist = data['dist_coeff']
        else:
            # allow empty
            dist = np.zeros((5,))

        return mtx, dist

    @staticmethod
    def resolve_calibration_path(calibration_path=None):
        candidates = []

        if calibration_path:
            explicit_path = Path(calibration_path)
            candidates.append(explicit_path)
            if not explicit_path.is_absolute():
                candidates.append(Path.cwd() / explicit_path)
                candidates.append(Path.cwd().parent / explicit_path)
                candidates.append(Path.cwd().parent.parent / explicit_path)

        package_dir = Path(__file__).resolve().parent
        candidates.append(package_dir / "CameraCalibration" / "calibration.npz")
        candidates.append(package_dir.parent / "CameraCalibration" / "calibration.npz")

        for candidate in candidates:
            if candidate.exists():
                return candidate

        raise FileNotFoundError(
            f"Could not locate calibration file. Tried: {', '.join(str(path) for path in candidates)}"
        )

    def __init__(self, calibration_path=None, camera_index=None, tag_id=None, marker_cm=None):
        # dictionary selection, adjust as needed
        self.aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_250)
        self.parameters = cv2.aruco.DetectorParameters()

        # create the detector object once
        self.detector = cv2.aruco.ArucoDetector(self.aruco_dict, self.parameters)

        # resolve values: constructor args > config > hardcoded defaults
        self.calibration_path = str(calibration_path)
        self.camera_index = int(camera_index if camera_index is not None else 1)
        self.selected_tag_id = int(tag_id if tag_id is not None else 20)    
        marker_cm_val = float(marker_cm if marker_cm is not None else 5.0)
        self.marker_length_m = marker_cm_val / 100.0

        try:
            calib_path = self.resolve_calibration_path(calibration_path)
            self.camera_matrix, self.dist_coeffs = self.load_calibration(calib_path)
        except Exception as e:
            print('Failed to load calibration:', e)
            sys.exit(1)

        self.fx = float(self.camera_matrix[0, 0])
        self.fy = float(self.camera_matrix[1, 1])
        self.cx = float(self.camera_matrix[0, 2])
        self.cy = float(self.camera_matrix[1, 2])

        self.cap = None

    def estimate_pose_single_markers(self, corners, marker_size, camera_matrix, dist_coeffs):
        """
        corners: list/array of detected marker corners from ArUco detector
        marker_size: side length of marker (same as self.marker_length_m)
        camera_matrix: intrinsic matrix
        dist_coeffs: distortion coefficients

        Returns:
            rvecs, tvecs, obj_points  (matching old estimatePoseSingleMarkers signature)
        """
        # 3D points of the square marker in its own coordinate frame
        marker_points = np.array([
            [-marker_size / 2,  marker_size / 2, 0],
            [ marker_size / 2,  marker_size / 2, 0],
            [ marker_size / 2, -marker_size / 2, 0],
            [-marker_size / 2, -marker_size / 2, 0]
        ], dtype=np.float32)

        rvecs = []
        tvecs = []
        obj_points = []

        for c in corners:
            # c is 4 corner points in image coordinates
            retval, rvec, tvec = cv2.solvePnP(
                marker_points,
                c,
                camera_matrix,
                dist_coeffs,
                useExtrinsicGuess=False,
                flags=cv2.SOLVEPNP_IPPE_SQUARE  # good for planar square markers
            )
            rvecs.append(rvec)
            tvecs.append(tvec)
            obj_points.append(marker_points)

        # To closely mimic old behavior you can return arrays:
        return np.array(rvecs), np.array(tvecs), np.array(obj_points)        

    def start_camera(self):
        self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            print('Failed to open camera')
            sys.exit(1)

        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        return self.cap

    def read_frame(self, cap):
        ret, frame = cap.read()
        if not ret:
            print('Failed to read frame from camera')
            return None
        return frame

    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = self.detector.detectMarkers(gray)

        detection = None

        if ids is not None:
            rvecs, tvecs, _ = self.estimate_pose_single_markers(
                corners,
                self.marker_length_m,
                self.camera_matrix,
                self.dist_coeffs
            )

            for i, marker_id in enumerate(ids.flatten()):
                if int(marker_id) != self.selected_tag_id:
                    continue

                c = corners[i]
                if c is None:
                    continue

                c = np.array(c, dtype=np.float32).reshape(4, 2)
                u, v = c.mean(axis=0)

                t = tvecs[i].reshape(3)
                z_m = float(t[2])

                # Pixel offset of tag center from optical center
                du = float(u - self.cx)
                dv = float(v - self.cy)

                # Parallel-plane assumption:
                # convert image displacement into real-world displacement at depth z_m
                x_m = (du * z_m) / self.fx
                y_m = (dv * z_m) / self.fy

                detection = {
                    'marker_id': int(marker_id),
                    'center_px': (float(u), float(v)),
                    'pixel_offset_from_center': (du, dv),

                    # Forward distance camera -> tag
                    'z_cm': z_m * 100.0,

                    # Real-world offset from camera optical axis at that depth
                    'x_from_center_cm': x_m * 100.0,
                    'y_from_center_cm': y_m * 100.0,

                    # Optional straight-line distance to tag center
                    'distance_cm': float(np.sqrt(x_m**2 + y_m**2 + z_m**2) * 100.0),

                    # Keep raw pose too
                    'translation_m': tuple(float(value) for value in t),
                }

                break

        return detection

    def quit_camera(self, cap=None):
        camera = cap if cap is not None else self.cap
        if camera is not None:
            camera.release()
        cv2.destroyAllWindows()

