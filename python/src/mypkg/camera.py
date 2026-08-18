
import sys
from pathlib import Path

import cv2
import numpy as np
import toml

 #Z - adding the npz file to proccess the data (path)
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

 #Z - finding the arqtag

    def __init__(self, calibration_path=None, camera_index=None, tag_id=None, marker_cm=None):
        # dictionary selection, adjust as needed
        self.aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_5X5_250)
        self.parameters = cv2.aruco.DetectorParameters()   #Z-detect the arqtags (referring to library)

        # create the detector object once
        self.detector = cv2.aruco.ArucoDetector(self.aruco_dict, self.parameters)  #Z-proccess the arqtags (referring to library)

#Z- informing the constant (path, index, ..) >> 
        # resolve values: constructor args > config > hardcoded defaults
        self.calibration_path = str(calibration_path)  #Z the path of the calibration.npz file
        self.camera_index = int(camera_index if camera_index is not None else 1)  #Z the index of the camera (Ex: 0,1,2,3)
        self.selected_tag_id = int(tag_id if tag_id is not None else 20)  #Z mentioned in Config and select randomly  (Ref:https://chev.me/arucogen/)
        marker_cm_val = float(marker_cm if marker_cm is not None else 5.0)   #Z size of the marker (Ref:https://chev.me/arucogen/)
        self.marker_length_m = marker_cm_val / 100.0

        try:
            calib_path = self.resolve_calibration_path(calibration_path)   #Z refer to the path
            self.camera_matrix, self.dist_coeffs = self.load_calibration(calib_path)   #Z it will load the matrix 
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

    def start_camera(self):    #Z start the camera and start recording video 
        self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            print('Failed to open camera')
            sys.exit(1)

        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))   #Z setting of the saved file
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)   #Z size of the height and width of the saved video file
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        return self.cap

    def read_frame(self, cap):   #Z read each photo frame of the video 
        ret, frame = cap.read()
        if not ret:
            print('Failed to read frame from camera')
            return None
        return frame

    def process_frame(self, frame):   #Z start proccesing each frame 
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = self.detector.detectMarkers(gray)

        detection = None

        if ids is not None:  #Z get info of the 4 corners of the arqtrag to introduce the trasnition vector (Camera to Arqtag), we have the camera and trasition vector >> we can find out about the position of each corner of the arqtag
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

                # Pixel offset of tag center from optical center   #Z center of the arqtag 
                du = float(u - self.cx)
                dv = float(v - self.cy)

                # Parallel-plane assumption:
                # convert image displacement into real-world displacement at depth z_m
                #Z conversion from pixel to mm 
                x_m = (du * z_m) / self.fx
                y_m = (dv * z_m) / self.fy

#Z compile all of the data into one dictionary to use them 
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

    def quit_camera(self, cap=None):   #Z quit camera 
        camera = cap if cap is not None else self.cap
        if camera is not None:
            camera.release()
        cv2.destroyAllWindows()

