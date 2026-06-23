
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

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

    def __init__(self, argv=None):
        p = argparse.ArgumentParser()
        default_calibration = Path(__file__).resolve().parent / 'CameraCalibration' / 'calibration.npz'
        p.add_argument('--calib', '-c', default=str(default_calibration), help='path to calibration .npz')
        p.add_argument('--camera', type=int, default=1)
        p.add_argument('--tag-id', type=int, default=20, help='ArUco marker ID to track')
        p.add_argument('--marker-cm', type=float, default=5.0, help='physical marker side length in cm')
        args = p.parse_args(argv)

        self.calibration_path = args.calib
        self.camera_index = args.camera
        self.selected_tag_id = args.tag_id
        self.marker_length_m = args.marker_cm / 100.0

        try:
            self.camera_matrix, self.dist_coeffs = self.load_calibration(self.calibration_path)
        except Exception as e:
            print('Failed to load calibration:', e)
            sys.exit(1)

        self.fx = float(self.camera_matrix[0, 0])
        self.fy = float(self.camera_matrix[1, 1])
        self.cx = float(self.camera_matrix[0, 2])
        self.cy = float(self.camera_matrix[1, 2])

        self.aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
        self.parameters = cv2.aruco.DetectorParameters_create()
        self.cap = None

    def start_camera(self):
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            print('Failed to open camera')
            sys.exit(1)

        return self.cap

    def read_frame(self, cap):
        ret, frame = cap.read()
        if not ret:
            print('Failed to read frame from camera')
            return None
        return frame

    def process_frame(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = cv2.aruco.detectMarkers(gray, self.aruco_dict, parameters=self.parameters)

        detection = 0

        if ids is not None:
            rvecs, tvecs, _ = cv2.aruco.estimatePoseSingleMarkers(corners, self.marker_length_m, self.camera_matrix, self.dist_coeffs)
            for i, marker_id in enumerate(ids.flatten()):
                if int(marker_id) != self.selected_tag_id:
                    continue

                c = corners[i]
                if c is None:
                    continue
                c = np.array(c).reshape(-1, 2)
                u, v = c.mean(axis=0)

                t = tvecs[i].reshape(3)
                z = t[2]
                dx_m = (u - self.cx) * z / self.fx
                dy_m = (v - self.cy) * z / self.fy

                detection = {
                        'marker_id': int(marker_id),
                        'center_px': (float(u), float(v)),
                        'translation_m': tuple(float(value) for value in t),
                        'distance_cm': float(np.linalg.norm(t) * 100.0),
                        'offset_cm': (float(dx_m * 100.0), float(dy_m * 100.0)),
                    }

        return detection

    def quit_camera(self, cap=None):
        camera = cap if cap is not None else self.cap
        if camera is not None:
            camera.release()
        cv2.destroyAllWindows()

