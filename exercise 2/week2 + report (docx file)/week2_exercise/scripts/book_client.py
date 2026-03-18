#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from week2_exercise.srv import BookLookup   # Import your custom service


class BookClient(Node):
    def __init__(self):
        super().__init__('book_client')

        # 1️⃣  Declare parameter "book_title"
        self.declare_parameter('book_title', 'The Great Gatsby')

        # 2️⃣  Create a service client for /book_lookup
        self.cli = self.create_client(BookLookup, 'book_lookup')

        # 3️⃣  Wait until the server is ready
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')

        self.get_logger().info('Book Client connected to /book_lookup')

    def send_request(self):
        # Get parameter value
        book_title = self.get_parameter('book_title').get_parameter_value().string_value

        # Create and fill the request
        request = BookLookup.Request()
        request.title = book_title

        self.get_logger().info(f"Sending request for title: '{book_title}'")

        # Send asynchronously and wait
        future = self.cli.call_async(request)
        rclpy.spin_until_future_complete(self, future)

        # Display result
        if future.result() is not None:
            response = future.result()
            self.get_logger().info(
                f"Response: available={response.available}, location='{response.location}'"
            )
        else:
            self.get_logger().error(f"Service call failed: {future.exception()}")


def main(args=None):
    rclpy.init(args=args)
    node = BookClient()
    node.send_request()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
