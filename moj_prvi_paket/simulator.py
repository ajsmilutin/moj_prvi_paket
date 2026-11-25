import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from rclpy.clock import Clock
from rclpy.duration import Duration
from math import sin
from moje_poruke.msg import MojaPrvaPoruka
from threading import Thread
from moje_poruke.srv import MojServis
import mujoco
import mujoco.viewer

def main() -> None:
    model = mujoco.MjModel.from_file("/home/ajsmilutin/predavanja_ws/src/moj_prvi_paket/urdf/moj_prvi_robot.mjcf")
    viewer = mujoco.viewer.launch_passive(model)
    while True:
        mujoco.mj_step(model)
        viewer.sync()
    viewer.close()
    mujoco.mj_free(model)


        

if __name__ == '__main__':
    main()
