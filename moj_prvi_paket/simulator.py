import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

from rclpy.duration import Duration
from math import sin
from moje_poruke.msg import MojaPrvaPoruka
from threading import Thread
from moje_poruke.srv import MojServis
import mujoco
import mujoco.viewer
from rclpy.node import Node
from sensor_msgs.msg import JointState
from rclpy.time import Time
from rosgraph_msgs.msg import Clock



def desired_state_callback(msg: JointState, desired_state: JointState) -> None:
    desired_state.position = msg.position


def main() -> None:
    rclpy.init()
    node = Node("simulator")
    model = mujoco.MjModel.from_xml_path("/home/ajsmilutin/predavanja_ws/src/moj_prvi_paket/urdf/moj_prvi_robot.mjcf")
    data = mujoco.MjData(model)
    viewer = mujoco.viewer.launch_passive(model, data)
    model.opt.timestep = 0.005

    spinner_thread = Thread(target=rclpy.spin, args=(node,))
    spinner_thread.start()

    joint_state_publisher = node.create_publisher(JointState, "/joint_states", 10)
    clock_publisher = node.create_publisher(Clock, "/clock", 10)

    desired_state = JointState()    
    desired_state.position = [1.0, 1.0]
    
    node.create_subscription(JointState, "/desired_state", lambda msg: desired_state_callback(msg, desired_state), 10)

    rate = node.create_rate(200)
    step = 0

    while True:        
        node.get_logger().warning(f"Desired state: {desired_state.position}")        
        data.ctrl[0] = (desired_state.position[0] - data.qpos[0]) * 10.0 - 2.5*data.qvel[0]
        data.ctrl[1] = (desired_state.position[1] - data.qpos[1]) * 10.0 - 2.5*data.qvel[1]
        mujoco.mj_step(model, data)
        msg = JointState()
        nanoseconds = int(step* 0.05 * 1000000000)
        clock = Clock()
        clock.clock.sec = nanoseconds // 1000000000
        clock.clock.nanosec = nanoseconds % 1000000000

        clock_publisher.publish(clock)
        if (step % 8 == 0):
            msg.header.stamp = clock.clock
            msg.name = ["prvi_zglob", "drugi_zglob"]
            msg.position = [data.qpos[0], data.qpos[1]]
            msg.velocity = [data.qvel[0], data.qvel[1]]
            msg.effort = [data.ctrl[0], data.ctrl[1]]
            joint_state_publisher.publish(msg)
        
        viewer.sync()
        rate.sleep()
        step += 1

    viewer.close()
    mujoco.mj_free(model)


        

if __name__ == '__main__':
    main()
