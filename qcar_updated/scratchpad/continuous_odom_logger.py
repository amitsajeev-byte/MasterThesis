#!/usr/bin/env python3
'''Continuous /odom logger for report data - unlike check_stop_latency.py/drive_and_log.py,
this does NOT auto-exit. Logs every /odom sample (wall time, ROS stamp, x, y, yaw, v, w) to CSV
until killed. Meant to run for an entire test session spanning multiple goals.'''
import csv
import math
import sys
import time

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry


def yaw_from_quat(q):
    siny_cosp = 2 * (q.w * q.z + q.x * q.y)
    cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
    return math.atan2(siny_cosp, cosy_cosp)


class ContinuousOdomLogger(Node):
    def __init__(self, log_path):
        super().__init__('continuous_odom_logger')
        self.log_file = open(log_path, 'w', newline='')
        self.writer = csv.writer(self.log_file)
        self.writer.writerow(['wall_t', 'stamp_t', 'x', 'y', 'yaw', 'v', 'w'])
        self.create_subscription(Odometry, '/odom', self.cb, 50)
        self.get_logger().info('logging /odom continuously to %s' % log_path)

    def cb(self, msg):
        stamp_t = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        yaw = yaw_from_quat(msg.pose.pose.orientation)
        self.writer.writerow([
            time.time(), stamp_t,
            msg.pose.pose.position.x, msg.pose.pose.position.y, yaw,
            msg.twist.twist.linear.x, msg.twist.twist.angular.z,
        ])
        self.log_file.flush()


def main():
    log_path = sys.argv[1] if len(sys.argv) > 1 else 'continuous_odom_%d.csv' % int(time.time())
    rclpy.init()
    node = ContinuousOdomLogger(log_path)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.log_file.close()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
