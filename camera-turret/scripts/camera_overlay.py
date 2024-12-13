#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class CrosshairOverlayNode(Node):
    def __init__(self):
        super().__init__('crosshair_overlay')

        # OpenCV için ROS - CV Bridge oluştur
        self.bridge = CvBridge()

        # Orijinal görüntüyü dinle
        self.image_sub = self.create_subscription(
            Image,
            '/camera1/image_raw',
            self.image_callback,
            10
        )

        # İşlenmiş görüntüyü yayınla
        self.processed_image_pub = self.create_publisher(
            Image,
            '/camera1/image_with_crosshair',
            10
        )

        self.get_logger().info("Crosshair Overlay Node başlatıldı.")

    def image_callback(self, msg):
        """
        Gelen görüntüyü işler ve üzerine crosshair çizer.
        """
        try:
            # ROS Image mesajını OpenCV formatına dönüştür
            frame = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            
            # Görüntü boyutlarını al
            height, width, _ = frame.shape
            
            # Crosshair koordinatlarını belirle
            center_x, center_y = width // 2, height // 2
            
            # Crosshair çiz: dikey ve yatay çizgi
            color = (0, 255, 0)  # Yeşil renk
            thickness = 2        # Çizgi kalınlığı
            cv2.line(frame, (center_x, 0), (center_x, height), color, thickness)
            cv2.line(frame, (0, center_y), (width, center_y), color, thickness)
            
            # İşlenmiş görüntüyü göster (isteğe bağlı)
            cv2.imshow("Camera with Crosshair", frame)
            cv2.waitKey(1)

            # İşlenmiş görüntüyü ROS Image mesajına dönüştür ve yayınla
            processed_image = self.bridge.cv2_to_imgmsg(frame, "bgr8")
            self.processed_image_pub.publish(processed_image)

        except Exception as e:
            self.get_logger().error(f"Görüntü işleme hatası: {e}")

def main(args=None):
    rclpy.init(args=args)

    node = CrosshairOverlayNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Node durduruldu.")
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

