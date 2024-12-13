#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from gazebo_msgs.srv import DeleteEntity
from gazebo_msgs.msg import ModelStates
from rclpy.qos import QoSProfile
import time

class DeleteModelsAboveX(Node):
    def __init__(self):
        super().__init__('delete_models_above_x')

        # Model durumlarını almak için subscriber
        qos = QoSProfile(depth=10)
        self.model_states_sub = self.create_subscription(
            ModelStates,
            '/gazebo/model_states',
            self.model_states_callback,
            qos
        )

        # DeleteEntity servisi için client
        self.delete_model_client = self.create_client(DeleteEntity, '/gazebo/delete_entity')
        while not self.delete_model_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn("DeleteEntity servisi bekleniyor...")

        self.get_logger().info("DeleteEntity servisi hazır.")
        self.model_states = None

    def model_states_callback(self, msg):
        """
        Model durumlarını callback ile al.
        """
        self.model_states = msg

    def delete_models(self):
        """
        X eşik değerine göre modelleri sil.
        """
        if self.model_states:
            self.get_logger().info("Model verileri alındı.")
            num_models = len(self.model_states.name)
            for i in range(num_models):
                # Her model için pose bilgisi kontrol et
                if i < len(self.model_states.pose):
                    model_x = self.model_states.pose[i].position.x
                    model_name = self.model_states.name[i]

                    # ground_plane ve camera_turret modelleri silinmesin
                    if model_name in ["ground_plane", "camera_turret"]:
                        continue

                    # Eğer x değeri 7.5'in üstündeyse modeli sil
                    if model_x > 7.5:
                        self.get_logger().info(f"Model {model_name} x={model_x} ile siliniyor.")
                        req = DeleteEntity.Request()
                        req.name = model_name
                        future = self.delete_model_client.call_async(req)
                        rclpy.spin_until_future_complete(self, future)

                        if future.result() is not None:
                            self.get_logger().info(f"Model {model_name} başarıyla silindi.")
                        else:
                            self.get_logger().error(f"Model {model_name} silinemedi: {future.exception()}")
        else:
            self.get_logger().warn("Model verileri alınamadı. Bekleniyor...")

def main(args=None):
    rclpy.init(args=args)
    node = DeleteModelsAboveX()

    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.1)
            node.delete_models()
            time.sleep(1)  # 1 saniye bekleme
    except KeyboardInterrupt:
        node.get_logger().info("Node durduruluyor.")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

