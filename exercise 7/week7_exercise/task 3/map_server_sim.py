from typing import List

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from nav_msgs.msg import OccupancyGrid
from geometry_msgs.msg import Pose


class MapServerSim(Node):
    """Simple map server that publishes a static OccupancyGrid once with TRANSIENT_LOCAL QoS."""

    def __init__(self) -> None:
        super().__init__('map_server_sim')

        # QoS: RELIABLE + TRANSIENT_LOCAL so late subscribers still receive the map
        qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
        )

        self._pub = self.create_publisher(OccupancyGrid, 'map', qos)

        # Map parameters
        self.declare_parameter('width', 100)
        self.declare_parameter('height', 100)
        self.declare_parameter('resolution', 0.1)

        width = int(self.get_parameter('width').value)
        height = int(self.get_parameter('height').value)
        resolution = float(self.get_parameter('resolution').value)

        # Create a very simple empty map (all free = 0)
        msg = OccupancyGrid()
        msg.header.frame_id = 'map'
        msg.info.resolution = resolution
        msg.info.width = width
        msg.info.height = height

        # Origin at (0, 0) with no rotation
        msg.info.origin = Pose()
        msg.info.origin.position.x = 0.0
        msg.info.origin.position.y = 0.0
        msg.info.origin.position.z = 0.0
        msg.info.origin.orientation.w = 1.0

        # All cells free (0); could also put obstacles as 100, unknown as -1
        data: List[int] = [0] * (width * height)
        msg.data = data

        self._map_msg = msg

        # Publish once after a short delay to ensure publisher is ready
        self._timer = self.create_timer(0.5, self._publish_once)

        self.get_logger().info(
            f'MapServerSim will publish a {width}x{height} map (res={resolution}) once with '
            'RELIABLE + TRANSIENT_LOCAL QoS.'
        )

    def _publish_once(self) -> None:
        self._map_msg.header.stamp = self.get_clock().now().to_msg()
        self._pub.publish(self._map_msg)
        self.get_logger().info('Map published on "map". Timer will now be cancelled.')
        self._timer.cancel()


def main(args=None) -> None:
    rclpy.init(args=args)
    node = MapServerSim()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
