#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from week2_exercise.srv import BookLookup  # generated from your Task 1 .srv

class BookServer(Node):
    def __init__(self):
        super().__init__('book_server')
        # Service name: /book_lookup
        self.srv = self.create_service(BookLookup, 'book_lookup', self.handle_book_lookup)

        # Hardcoded “catalog”: title -> location
        self.catalog = {
            "The Great Gatsby": "Aisle 3, Shelf B2",
            "To Kill a Mockingbird": "Aisle 1, Shelf A1",
            "1984": "Aisle 2, Shelf C4",
            "Pride and Prejudice": "Aisle 5, Shelf D3",
            "Moby-Dick": "Aisle 4, Shelf E2"
        }

        self.get_logger().info("Book Server is ready on service /book_lookup")

    def handle_book_lookup(self, request, response):
        title = request.title
        self.get_logger().info(f"Request received for title: '{title}'")

        if title in self.catalog:
            response.available = True
            response.location = self.catalog[title]
            self.get_logger().info(f"Found: available=True, location='{response.location}'")
        else:
            response.available = False
            response.location = "N/A"
            self.get_logger().info("Not found: available=False, location='N/A'")

        return response

def main(args=None):
    rclpy.init(args=args)
    node = BookServer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
