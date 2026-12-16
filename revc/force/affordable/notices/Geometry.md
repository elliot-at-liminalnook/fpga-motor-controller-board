# Dimensions used in the payload experiment

The analysis converts the published joint translations and rotations to the horizontal moment arms of gravity. We read the authors' versions at [541a93a](https://github.com/Frank-ZY-Dou/Dynamics-Modeling/tree/541a93aac4368e73883e86a51f31a7add6bde059/NeuralActuator). No simulator meshes, controller code or executable robot assets are included.

- [OpenManipulator-X](https://github.com/Frank-ZY-Dou/Dynamics-Modeling/blob/541a93aac4368e73883e86a51f31a7add6bde059/NeuralActuator/robot/open_manipulator_x.xml), copyright 2025 ROBOTIS Co., Ltd., [Apache 2.0](OpenManipulator-X.txt). SHA-256 `6909a74da4c62476ba132c4ae597510f4e8c38457bbb0383e89e2016f129e468`.
- [SO-101](https://github.com/Frank-ZY-Dou/Dynamics-Modeling/blob/541a93aac4368e73883e86a51f31a7add6bde059/NeuralActuator/robot_so101/so101_torque_scene.xml), copyright The Robot Studio / SO-ARM100 contributors, [Apache 2.0](SO-101.txt). SHA-256 `031a4a67965749743921dde403d8946f27c8a108141fc51354388340921313da`.

The test uses the OpenManipulator end target and SO-101 gripper frame as nominal payload points. The actual mass centre, contact and angle calibration may differ.
