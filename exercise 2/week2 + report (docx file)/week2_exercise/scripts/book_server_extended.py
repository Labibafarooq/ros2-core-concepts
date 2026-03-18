#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from week2_exercise.srv import BookLookup
from difflib import SequenceMatcher

class BookServerExtended(Node):
    def __init__(self):
        super().__init__('book_server_extended')
        # Offer the SAME service name so the existing client can call it
        self.srv = self.create_service(BookLookup, 'book_lookup', self.handle_book_lookup)

        # Catalog (same as before)
        self.catalog = {
            "The Great Gatsby": "Aisle 3, Shelf B2",
            "To Kill a Mockingbird": "Aisle 1, Shelf A1",
            "1984": "Aisle 2, Shelf C4",
            "Pride and Prejudice": "Aisle 5, Shelf D3",
            "Moby-Dick": "Aisle 4, Shelf E2"
        }

        self.get_logger().info("Extended Book Server ready on /book_lookup (case-insensitive substring + best match)")

    def score_match(self, query: str, title: str) -> float:
        """Score similarity (0..1). Exact substring → bonus, else similarity ratio."""
        q = query.lower().strip()
        t = title.lower()
        # exact substring bonus
        if q in t:
            return 1.0 + len(q) / max(1, len(t))  # prefer longer substring coverage on shorter titles
        # fallback to fuzzy similarity
        return SequenceMatcher(None, q, t).ratio()

    def handle_book_lookup(self, request, response):
        q = request.title.strip()
        self.get_logger().info(f"Request received (extended) for: '{q}'")

        if not q:
            response.available = False
            response.location = "N/A"
            self.get_logger().info("Empty query → Not found.")
            return response

        # Find candidates that contain query as case-insensitive substring
        candidates = []
        for title, location in self.catalog.items():
            if q.lower() in title.lower():
                candidates.append((title, location))

        best_title = None
        best_location = "N/A"

        if candidates:
            # Choose best by score (substring bonus), then tie-break by shortest title
            best_title, best_location = max(
                candidates,
                key=lambda tl: (self.score_match(q, tl[0]), -len(tl[0]))
            )
            response.available = True
            response.location = best_location
            self.get_logger().info(
                f"Substring match → best='{best_title}', location='{best_location}'"
            )
            return response

        # If no substring matches, fall back to best fuzzy match among all titles (optional nice-to-have)
        best_title, best_location, best_score = None, "N/A", 0.0
        for title, location in self.catalog.items():
            s = self.score_match(q, title)
            if s > best_score:
                best_score = s
                best_title, best_location = title, location

        # Decide threshold—only return if somewhat similar, else “N/A”
        if best_score >= 0.6:
            response.available = True
            response.location = best_location
            self.get_logger().info(
                f"No substring; fuzzy best='{best_title}' (score={best_score:.2f}), location='{best_location}'"
            )
        else:
            response.available = False
            response.location = "N/A"
            self.get_logger().info("No good match → Not found.")
        return response


def main(args=None):
    rclpy.init(args=args)
    node = BookServerExtended()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
