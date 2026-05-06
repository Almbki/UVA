-- MySQL dump 10.13  Distrib 8.0.33, for Win64 (x86_64)
--
-- Host: 172.26.184.164    Database: noperson
-- ------------------------------------------------------
-- Server version	8.0.45-0ubuntu0.22.04.1

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `banner`
--

DROP TABLE IF EXISTS `banner`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `banner` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '轮播图ID（主键）',
  `title` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '轮播图标题',
  `image_url` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '轮播图图片URL',
  `target_url` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '点击跳转URL',
  `type` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '用户类型：farmer(农户) 或 flyer(飞手)',
  `sort` int NOT NULL DEFAULT '0' COMMENT '排序，数字越小越靠前',
  `status` int NOT NULL DEFAULT '1' COMMENT '状态：0-禁用 1-启用',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_type` (`type`) USING BTREE,
  KEY `idx_status` (`status`) USING BTREE,
  KEY `idx_sort` (`sort`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='轮播图表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `banner`
--

/*!40000 ALTER TABLE `banner` DISABLE KEYS */;
/*!40000 ALTER TABLE `banner` ENABLE KEYS */;

--
-- Table structure for table `demand`
--

DROP TABLE IF EXISTS `demand`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `demand` (
  `demand_id` bigint NOT NULL AUTO_INCREMENT COMMENT '需求ID（主键）',
  `farmer_id` bigint NOT NULL COMMENT '农户ID（关联sys_user.user_id）',
  `flyer_id` bigint DEFAULT NULL COMMENT '飞手ID（接单后赋值，关联sys_user.user_id）',
  `report_id` bigint DEFAULT NULL COMMENT '关联巡检报告ID',
  `device_id` bigint DEFAULT NULL COMMENT '关联设备ID',
  `land_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '地块名称',
  `land_boundary` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '地块边界（经纬度）',
  `crop_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '作物类型',
  `pest_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '病虫害类型',
  `land_location` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '地块位置',
  `land_area` bigint DEFAULT NULL COMMENT '地块面积（亩）',
  `expected_time` datetime DEFAULT NULL COMMENT '期望作业时间',
  `budget` decimal(10,2) DEFAULT NULL COMMENT '预算金额',
  `status` int NOT NULL COMMENT '状态（0-待接取，1-处理中，2-作业中，3-待确认，4-已完成，5-已取消）',
  `accept_time` datetime DEFAULT NULL COMMENT '接单时间',
  `start_time` datetime DEFAULT NULL COMMENT '开始作业时间',
  `complete_time` datetime DEFAULT NULL COMMENT '完成作业时间',
  `cancel_time` datetime DEFAULT NULL COMMENT '取消时间',
  `cancel_reason` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '取消原因',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `order_type` int DEFAULT NULL COMMENT '1是喷洒，2是巡检',
  `inspection_purpose` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '巡检目的（只有巡检才会有）',
  `expected_resolution` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '期待分辨率（只有巡检才会有）',
  `land_id` bigint DEFAULT NULL COMMENT '地块ID(只有喷洒有)',
  `payment_amount` double DEFAULT NULL COMMENT '实际支付金额',
  `payment_status` int DEFAULT NULL COMMENT '支付状态：0-未支付，1-已支付，2-支付失败',
  `payment_time` datetime DEFAULT NULL COMMENT '支付时间',
  `payment_method` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '支付方式：balance-余额支付',
  `payment_record_id` bigint DEFAULT NULL COMMENT '支付记录ID',
  PRIMARY KEY (`demand_id`) USING BTREE,
  KEY `idx_farmer_id` (`farmer_id`) USING BTREE,
  KEY `idx_flyer_id` (`flyer_id`) USING BTREE,
  KEY `idx_status` (`status`) USING BTREE,
  KEY `idx_payment_status` (`payment_status`) USING BTREE,
  KEY `idx_payment_time` (`payment_time`) USING BTREE,
  KEY `idx_payment_method` (`payment_method`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=35 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='喷洒需求表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `demand`
--

/*!40000 ALTER TABLE `demand` DISABLE KEYS */;
INSERT INTO `demand` VALUES (20,1,NULL,NULL,NULL,'Zhangjiawan Wheat Field','39.9042,116.4074,39.9142,116.4174,39.9142,116.4074,39.9042,116.4074','Wheat','Aphid','Chaoyang District, Beijing',50,'2025-01-15 08:00:00',1500.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(21,1,NULL,NULL,NULL,'Lijiapo Corn Field','39.9242,116.4274,39.9342,116.4374,39.9342,116.4274,39.9242,116.4274','Corn','Corn Borer','Chaoyang District, Beijing',30,'2025-01-16 14:00:00',900.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(22,3,NULL,NULL,NULL,'Wang Family Orchard','39.8942,116.3974,39.9042,116.4074,39.9042,116.3974,39.8942,116.3974','Apple','Red Spider Mite','Haidian District, Beijing',20,'2025-01-17 09:00:00',1200.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(23,3,NULL,NULL,NULL,'Zhao Family Vegetable Base','39.8842,116.3874,39.8942,116.3974,39.8942,116.3874,39.8842,116.3874','Cucumber','Downy Mildew','Haidian District, Beijing',15,'2025-01-18 10:00:00',750.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(24,6,NULL,NULL,NULL,'Cai Family Rice Field','39.9342,116.4374,39.9442,116.4474,39.9442,116.4374,39.9342,116.4374','Rice','Rice Planthopper','Tongzhou District, Beijing',40,'2025-01-19 08:30:00',1600.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(25,6,NULL,NULL,NULL,'Tianyou Orchard','39.9442,116.4474,39.9542,116.4574,39.9542,116.4474,39.9442,116.4474','Pear','Pear Psylla','Tongzhou District, Beijing',25,'2025-01-20 15:00:00',1000.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(26,6,NULL,NULL,NULL,'Vegetable Greenhouse Inspection','39.9542,116.4574,39.9642,116.4674,39.9642,116.4574,39.9542,116.4574','Vegetable',NULL,'Tongzhou District, Beijing',10,'2025-01-21 09:30:00',800.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,2,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(27,7,NULL,NULL,NULL,'Fangjia Rice Field','39.8742,116.3774,39.8842,116.3874,39.8842,116.3774,39.8742,116.3774','Rice','Sheath Blight','Shunyi District, Beijing',35,'2025-01-22 14:30:00',1400.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(28,7,NULL,NULL,NULL,'Orchard Pest Inspection','39.8642,116.3674,39.8742,116.3774,39.8742,116.3674,39.8642,116.3674','Orange',NULL,'Shunyi District, Beijing',18,'2025-01-23 10:30:00',900.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,2,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(29,9,NULL,NULL,NULL,'HZH Wheat Field','39.9642,116.4674,39.9742,116.4774,39.9742,116.4674,39.9642,116.4674','Wheat','Powdery Mildew','Changping District, Beijing',60,'2025-01-24 08:00:00',1800.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(30,9,NULL,NULL,NULL,'Corn Field Inspection','39.9742,116.4774,39.9842,116.4874,39.9842,116.4774,39.9742,116.4774','Corn',NULL,'Changping District, Beijing',22,'2025-01-25 16:00:00',1100.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,2,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(31,9,NULL,NULL,NULL,'Vegetable Base Spraying','39.9842,116.4874,39.9942,116.4974,39.9942,116.4874,39.9842,116.4874','Tomato','Late Blight','Changping District, Beijing',28,'2025-01-26 09:00:00',1260.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(32,1,NULL,NULL,NULL,'Spring Wheat Pest Control','39.8542,116.3574,39.8642,116.3674,39.8642,116.3574,39.8542,116.3574','Wheat','Rust','Daxing District, Beijing',55,'2025-01-27 13:00:00',1650.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(33,3,NULL,NULL,NULL,'Orchard Spring Inspection','39.8442,116.3474,39.8542,116.3574,39.8542,116.3474,39.8442,116.3474','Apple',NULL,'Daxing District, Beijing',17,'2025-01-28 11:00:00',850.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,2,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL),(34,6,NULL,NULL,NULL,'Rice Field Pest Control','39.8342,116.3374,39.8442,116.3474,39.8442,116.3374,39.8342,116.3374','Rice','Striped Stem Borer','Daxing District, Beijing',45,'2025-01-29 15:30:00',1800.00,0,NULL,NULL,NULL,NULL,NULL,'2026-04-06 00:19:54',NULL,1,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL);
/*!40000 ALTER TABLE `demand` ENABLE KEYS */;

--
-- Table structure for table `demand_feedback`
--

DROP TABLE IF EXISTS `demand_feedback`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `demand_feedback` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT 'Feedback ID',
  `demand_id` bigint NOT NULL COMMENT 'Demand ID',
  `farmer_id` bigint NOT NULL COMMENT 'Farmer ID',
  `farmer_name` varchar(100) NOT NULL COMMENT 'Farmer name',
  `flyer_id` bigint NOT NULL COMMENT 'Flyer ID',
  `flyer_name` varchar(100) NOT NULL COMMENT 'Flyer name',
  `feedback_type` varchar(50) NOT NULL COMMENT 'Feedback type',
  `feedback_content` text COMMENT 'Feedback content',
  `feedback_images` text COMMENT '反馈图片URLs，多个用逗号分隔',
  `status` varchar(20) NOT NULL DEFAULT 'pending' COMMENT 'Status',
  `admin_id` bigint DEFAULT NULL COMMENT 'Admin ID',
  `admin_name` varchar(100) DEFAULT NULL COMMENT 'Admin name',
  `audit_time` datetime DEFAULT NULL COMMENT 'Audit time',
  `audit_remark` text COMMENT 'Audit remark',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Create time',
  `update_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'Update time',
  PRIMARY KEY (`id`),
  KEY `idx_demand_id` (`demand_id`),
  KEY `idx_farmer_id` (`farmer_id`),
  KEY `idx_flyer_id` (`flyer_id`),
  KEY `idx_status` (`status`),
  CONSTRAINT `demand_feedback_ibfk_1` FOREIGN KEY (`demand_id`) REFERENCES `demand` (`demand_id`) ON DELETE CASCADE,
  CONSTRAINT `demand_feedback_ibfk_2` FOREIGN KEY (`farmer_id`) REFERENCES `sys_user` (`user_id`) ON DELETE CASCADE,
  CONSTRAINT `demand_feedback_ibfk_3` FOREIGN KEY (`flyer_id`) REFERENCES `sys_user` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Demand feedback table';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `demand_feedback`
--

/*!40000 ALTER TABLE `demand_feedback` DISABLE KEYS */;
/*!40000 ALTER TABLE `demand_feedback` ENABLE KEYS */;

--
-- Table structure for table `device_activity`
--

DROP TABLE IF EXISTS `device_activity`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `device_activity` (
  `activity_id` bigint NOT NULL AUTO_INCREMENT COMMENT '动态ID（主键）',
  `device_id` bigint NOT NULL COMMENT '设备ID（关联drone_device.device_id）',
  `activity_type` int NOT NULL COMMENT '动态类型：1-设备上线 2-设备下线 3-设备维护 4-设备归还 5-设备租借 6-状态变更',
  `activity_desc` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '动态描述',
  `operator_id` bigint DEFAULT NULL COMMENT '操作人ID（关联sys_user.user_id）',
  `operator_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '操作人姓名',
  `before_status` int DEFAULT NULL COMMENT '变更前状态',
  `after_status` int DEFAULT NULL COMMENT '变更后状态',
  `create_time` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`activity_id`) USING BTREE,
  KEY `idx_device_id` (`device_id`) USING BTREE,
  KEY `idx_create_time` (`create_time` DESC) USING BTREE,
  KEY `idx_activity_type` (`activity_type`) USING BTREE,
  CONSTRAINT `fk_activity_device` FOREIGN KEY (`device_id`) REFERENCES `drone_device` (`device_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='设备动态记录表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `device_activity`
--

/*!40000 ALTER TABLE `device_activity` DISABLE KEYS */;
/*!40000 ALTER TABLE `device_activity` ENABLE KEYS */;

--
-- Table structure for table `device_maintain_record`
--

DROP TABLE IF EXISTS `device_maintain_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `device_maintain_record` (
  `record_id` bigint NOT NULL AUTO_INCREMENT COMMENT '保养记录ID（主键）',
  `device_id` bigint NOT NULL COMMENT '设备ID',
  `operator_id` bigint DEFAULT NULL COMMENT '操作人ID（飞手/管理员，关联sys_user.user_id）',
  `maintain_type` int DEFAULT NULL COMMENT '维护类型（1：常规保养 2：故障维修）',
  `fault_description` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '故障描述（维修时必填）',
  `maintain_content` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '维护内容',
  `cost` decimal(10,2) DEFAULT NULL COMMENT '维护费用',
  `replace_parts` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '更换配件（逗号分隔）',
  `maintain_time` datetime DEFAULT NULL COMMENT '维护时间',
  `status` int DEFAULT '0' COMMENT '状态（0：待审核 1：已确认）',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`record_id`) USING BTREE,
  KEY `idx_device_id` (`device_id`) USING BTREE,
  KEY `idx_operator_id` (`operator_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='设备保养记录表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `device_maintain_record`
--

/*!40000 ALTER TABLE `device_maintain_record` DISABLE KEYS */;
/*!40000 ALTER TABLE `device_maintain_record` ENABLE KEYS */;

--
-- Table structure for table `device_rental`
--

DROP TABLE IF EXISTS `device_rental`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `device_rental` (
  `rental_id` bigint NOT NULL AUTO_INCREMENT COMMENT '租借记录ID（主键）',
  `device_id` bigint NOT NULL COMMENT '设备ID（关联drone_device.device_id）',
  `owner_id` bigint NOT NULL COMMENT '机主ID（关联user_owner.id）',
  `flyer_id` bigint NOT NULL COMMENT '飞手ID（关联sys_user.user_id）',
  `rental_start_time` datetime NOT NULL COMMENT '租借开始时间',
  `rental_end_time` datetime DEFAULT NULL COMMENT '租借结束时间',
  `rental_status` int NOT NULL DEFAULT '1' COMMENT '租借状态：1-租借中 2-已归还 3-已取消',
  `rental_amount` decimal(10,2) DEFAULT NULL COMMENT '租借费用',
  `payment_status` int DEFAULT '0' COMMENT '支付状态：0-未支付 1-已支付 2-支付失败',
  `payment_time` datetime DEFAULT NULL COMMENT '支付时间',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '备注',
  PRIMARY KEY (`rental_id`) USING BTREE,
  KEY `idx_device_id` (`device_id`) USING BTREE,
  KEY `idx_flyer_id` (`flyer_id`) USING BTREE,
  KEY `idx_owner_id` (`owner_id`) USING BTREE,
  KEY `idx_rental_status` (`rental_status`) USING BTREE,
  CONSTRAINT `fk_rental_device` FOREIGN KEY (`device_id`) REFERENCES `drone_device` (`device_id`) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='设备租借记录表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `device_rental`
--

/*!40000 ALTER TABLE `device_rental` DISABLE KEYS */;
/*!40000 ALTER TABLE `device_rental` ENABLE KEYS */;

--
-- Table structure for table `drone_device`
--

DROP TABLE IF EXISTS `drone_device`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `drone_device` (
  `device_id` bigint NOT NULL AUTO_INCREMENT COMMENT '设备ID（主键）',
  `owner_id` bigint NOT NULL COMMENT '机主ID（关联user_owner.user_id）',
  `device_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '设备名称',
  `model` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '设备型号',
  `brand` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '品牌',
  `device_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '设备编号（唯一标识）',
  `purchase_time` date DEFAULT NULL COMMENT '购买时间',
  `status` int NOT NULL DEFAULT '1' COMMENT '状态：0-停用 1-正常 2-维修中 3-已报废',
  `max_load` decimal(8,2) DEFAULT NULL COMMENT '最大载重（kg）',
  `endurance` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '续航时间（分钟）',
  `flyer_id` bigint DEFAULT NULL COMMENT '当前绑定飞手ID（关联sys_user.user_id）',
  `last_maintain_time` datetime DEFAULT NULL COMMENT '最后保养时间',
  `working_hours` decimal(10,2) DEFAULT '0.00' COMMENT '累计工作时长（小时）',
  `insurance_expire_time` date DEFAULT NULL COMMENT '保险到期时间',
  `is_deleted` int DEFAULT '0' COMMENT '逻辑删除：0-正常 1-删除',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `manufacturer` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '设备制造商',
  `picture` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '设备图片',
  `rental_status` int NOT NULL DEFAULT '0' COMMENT '租借状态：0-可租借 1-已租借 2-审核中',
  PRIMARY KEY (`device_id`) USING BTREE,
  UNIQUE KEY `uk_device_no` (`device_no`) USING BTREE,
  KEY `idx_owner_id` (`owner_id`) USING BTREE,
  KEY `idx_status` (`status`) USING BTREE,
  KEY `idx_current_flyer_id` (`flyer_id`) USING BTREE,
  KEY `idx_rental_status` (`rental_status`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='无人机设备表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `drone_device`
--

/*!40000 ALTER TABLE `drone_device` DISABLE KEYS */;
/*!40000 ALTER TABLE `drone_device` ENABLE KEYS */;

--
-- Table structure for table `evaluation_record`
--

DROP TABLE IF EXISTS `evaluation_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `evaluation_record` (
  `evaluation_id` bigint NOT NULL AUTO_INCREMENT COMMENT '评价ID（主键）',
  `order_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '订单类型',
  `order_id` bigint DEFAULT NULL COMMENT '订单ID',
  `evaluator_id` bigint DEFAULT NULL COMMENT '评价人ID（关联sys_user.user_id）',
  `evaluatee_id` bigint DEFAULT NULL COMMENT '被评价人ID（关联sys_user.user_id）',
  `score` int DEFAULT NULL COMMENT '评分（1-5星）',
  `content` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '评价内容',
  `evaluatee_role` int DEFAULT NULL COMMENT '被评价人角色（1-飞手 2-农户）',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`evaluation_id`) USING BTREE,
  KEY `idx_evaluatee_id` (`evaluatee_id`) USING BTREE,
  KEY `idx_order_id` (`order_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='评价记录表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `evaluation_record`
--

/*!40000 ALTER TABLE `evaluation_record` DISABLE KEYS */;
/*!40000 ALTER TABLE `evaluation_record` ENABLE KEYS */;

--
-- Table structure for table `farmer_favorite_address`
--

DROP TABLE IF EXISTS `farmer_favorite_address`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `farmer_favorite_address` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `farmer_id` bigint NOT NULL COMMENT '农户ID（关联sys_user.user_id）',
  `order_type` int NOT NULL COMMENT '需求类型：1-喷洒，2-巡检',
  `land_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '地块名称',
  `land_boundary` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '地块边界（经纬度）',
  `crop_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '作物类型',
  `land_location` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '地块位置',
  `land_area` bigint NOT NULL COMMENT '地块面积（亩）',
  `pest_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '病虫害类型（仅喷洒需求有）',
  `inspection_purpose` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '巡检目的（仅巡检需求有）',
  `expected_resolution` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '期望分辨率（仅巡检需求有）',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_farmer_order_type` (`farmer_id`,`order_type`) USING BTREE,
  CONSTRAINT `fk_farmer_address` FOREIGN KEY (`farmer_id`) REFERENCES `sys_user` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='农户常用地址表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `farmer_favorite_address`
--

/*!40000 ALTER TABLE `farmer_favorite_address` DISABLE KEYS */;
/*!40000 ALTER TABLE `farmer_favorite_address` ENABLE KEYS */;

--
-- Table structure for table `flyer_complaint`
--

DROP TABLE IF EXISTS `flyer_complaint`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `flyer_complaint` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `order_id` bigint NOT NULL,
  `reporter_id` bigint NOT NULL,
  `target_id` bigint NOT NULL,
  `reason` varchar(255) NOT NULL,
  `status` int DEFAULT '0',
  `result` varchar(255) DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_order_reporter` (`order_id`,`reporter_id`),
  KEY `idx_target_id` (`target_id`),
  KEY `idx_status` (`status`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `flyer_complaint`
--

/*!40000 ALTER TABLE `flyer_complaint` DISABLE KEYS */;
/*!40000 ALTER TABLE `flyer_complaint` ENABLE KEYS */;

--
-- Table structure for table `flyer_evaluation`
--

DROP TABLE IF EXISTS `flyer_evaluation`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `flyer_evaluation` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `order_id` bigint NOT NULL,
  `flyer_id` bigint NOT NULL,
  `farmer_id` bigint NOT NULL,
  `score_quality` int NOT NULL,
  `score_punctuality` int NOT NULL,
  `score_attitude` int NOT NULL,
  `score_efficiency` int NOT NULL,
  `comment` varchar(500) DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_order_farmer` (`order_id`,`farmer_id`),
  KEY `idx_flyer_id` (`flyer_id`),
  KEY `idx_farmer_id` (`farmer_id`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `flyer_evaluation`
--

/*!40000 ALTER TABLE `flyer_evaluation` DISABLE KEYS */;
/*!40000 ALTER TABLE `flyer_evaluation` ENABLE KEYS */;

--
-- Table structure for table `message`
--

DROP TABLE IF EXISTS `message`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `message` (
  `message_id` bigint NOT NULL AUTO_INCREMENT COMMENT '消息ID（主键）',
  `conversation_id` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '会话ID（用于标识唯一的对话）',
  `sender_id` bigint NOT NULL COMMENT '发送者ID（关联sys_user.user_id）',
  `receiver_id` bigint NOT NULL COMMENT '接收者ID（关联sys_user.user_id）',
  `message_type` tinyint NOT NULL DEFAULT '1' COMMENT '消息类型：1-文本消息 2-图片 3-订单相关',
  `content` varchar(2000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '消息内容',
  `is_read` tinyint NOT NULL DEFAULT '0' COMMENT '是否已读：0-未读 1-已读',
  `related_order_id` bigint DEFAULT NULL COMMENT '关联订单ID',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '发送时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`message_id`) USING BTREE,
  KEY `idx_conversation_id` (`conversation_id`) USING BTREE,
  KEY `idx_sender_id` (`sender_id`) USING BTREE,
  KEY `idx_receiver_id` (`receiver_id`) USING BTREE,
  KEY `idx_create_time` (`create_time`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='用户消息表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `message`
--

/*!40000 ALTER TABLE `message` DISABLE KEYS */;
INSERT INTO `message` VALUES (1,'conv_2a0a6de8fef64b6da5cce047a914bed2',12,1,1,'',1,NULL,'2026-04-06 18:43:12',NULL),(2,'conv_2a0a6de8fef64b6da5cce047a914bed2',12,1,1,'test',0,NULL,'2026-04-06 18:52:26',NULL);
/*!40000 ALTER TABLE `message` ENABLE KEYS */;

--
-- Table structure for table `notification`
--

DROP TABLE IF EXISTS `notification`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notification` (
  `notification_id` bigint NOT NULL AUTO_INCREMENT COMMENT '通知ID（主键）',
  `user_id` bigint NOT NULL COMMENT '接收用户ID（关联sys_user.user_id）',
  `title` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '通知标题',
  `content` varchar(2000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '通知内容',
  `notify_type` int NOT NULL COMMENT '通知类型：1-系统通知 2-订单通知 3-审核通知 4-评价通知',
  `related_id` bigint DEFAULT NULL COMMENT '关联ID（如订单ID、评价ID等）',
  `is_read` int DEFAULT '0' COMMENT '是否已读：0-未读 1-已读',
  `read_time` datetime DEFAULT NULL COMMENT '阅读时间',
  `send_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '发送时间',
  `expire_time` datetime DEFAULT NULL COMMENT '过期时间（null表示永久有效）',
  `is_deleted` int DEFAULT '0' COMMENT '逻辑删除：0-正常 1-删除',
  PRIMARY KEY (`notification_id`) USING BTREE,
  KEY `idx_user_id` (`user_id`) USING BTREE,
  KEY `idx_is_read` (`is_read`) USING BTREE,
  KEY `idx_notify_type` (`notify_type`) USING BTREE,
  KEY `idx_related_id` (`related_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='通知表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notification`
--

/*!40000 ALTER TABLE `notification` DISABLE KEYS */;
/*!40000 ALTER TABLE `notification` ENABLE KEYS */;

--
-- Table structure for table `payment_log`
--

DROP TABLE IF EXISTS `payment_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `order_id` varchar(50) NOT NULL,
  `order_type` varchar(20) NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `status` varchar(20) NOT NULL,
  `payment_method` varchar(20) NOT NULL,
  `transaction_id` varchar(100) DEFAULT NULL,
  `create_time` datetime NOT NULL,
  `remark` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_order_id` (`order_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_create_time` (`create_time`),
  CONSTRAINT `payment_log_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `sys_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_log`
--

/*!40000 ALTER TABLE `payment_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_log` ENABLE KEYS */;

--
-- Table structure for table `payment_order`
--

DROP TABLE IF EXISTS `payment_order`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_order` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `order_id` varchar(50) NOT NULL,
  `order_type` varchar(20) NOT NULL,
  `user_id` bigint NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `payment_method` varchar(20) NOT NULL,
  `out_trade_no` varchar(100) NOT NULL,
  `status` varchar(20) NOT NULL,
  `create_time` datetime NOT NULL,
  `pay_time` datetime DEFAULT NULL,
  `refund_time` datetime DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_order_id` (`order_id`),
  KEY `idx_order_type` (`order_type`),
  KEY `idx_out_trade_no` (`out_trade_no`),
  KEY `idx_user_id` (`user_id`),
  CONSTRAINT `payment_order_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `sys_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_order`
--

/*!40000 ALTER TABLE `payment_order` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_order` ENABLE KEYS */;

--
-- Table structure for table `payment_record`
--

DROP TABLE IF EXISTS `payment_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `payment_record` (
  `payment_id` bigint NOT NULL AUTO_INCREMENT COMMENT '支付记录ID（主键）',
  `trade_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '交易单号',
  `order_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '订单类型（INSPECTION-巡检 SPRAY-喷洒）',
  `order_id` bigint DEFAULT NULL COMMENT '关联订单/需求ID',
  `payer_id` bigint DEFAULT NULL COMMENT '支付人ID（农户，关联sys_user.user_id）',
  `amount` decimal(10,2) NOT NULL COMMENT '支付金额',
  `payment_method` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '支付方式（WECHAT-微信 ALIPAY-支付宝）',
  `transaction_id` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '第三方交易号',
  `status` int NOT NULL COMMENT '状态（0-待支付 1-已支付 2-支付失败）',
  `pay_time` datetime DEFAULT NULL COMMENT '支付时间',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`payment_id`) USING BTREE,
  KEY `idx_order_id` (`order_id`) USING BTREE,
  KEY `idx_payer_id` (`payer_id`) USING BTREE,
  KEY `idx_status` (`status`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='支付记录表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `payment_record`
--

/*!40000 ALTER TABLE `payment_record` DISABLE KEYS */;
/*!40000 ALTER TABLE `payment_record` ENABLE KEYS */;

--
-- Table structure for table `settlement_record`
--

DROP TABLE IF EXISTS `settlement_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `settlement_record` (
  `settlement_id` bigint NOT NULL AUTO_INCREMENT COMMENT '结算单ID（主键）',
  `flyer_id` bigint NOT NULL COMMENT '飞手ID（关联sys_user.user_id）',
  `order_id` bigint NOT NULL COMMENT '关联订单ID',
  `order_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '订单类型',
  `order_amount` decimal(10,2) NOT NULL COMMENT '订单总金额',
  `platform_fee` decimal(10,2) NOT NULL COMMENT '平台手续费（10%）',
  `flyer_income` decimal(10,2) NOT NULL COMMENT '飞手收入（订单金额-手续费）',
  `status` int NOT NULL COMMENT '状态（0-待结算 1-已结算）',
  `settlement_time` datetime DEFAULT NULL COMMENT '结算时间',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`settlement_id`) USING BTREE,
  KEY `idx_flyer_id` (`flyer_id`) USING BTREE,
  KEY `idx_order_id` (`order_id`) USING BTREE,
  KEY `idx_status` (`status`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='结算记录表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `settlement_record`
--

/*!40000 ALTER TABLE `settlement_record` DISABLE KEYS */;
/*!40000 ALTER TABLE `settlement_record` ENABLE KEYS */;

--
-- Table structure for table `sys_admin`
--

DROP TABLE IF EXISTS `sys_admin`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_admin` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '管理员ID（主键）',
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '用户名（登录用，唯一）',
  `password` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '密码（BCrypt加密）',
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '手机号',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `last_login_time` datetime DEFAULT NULL COMMENT '最后登录时间',
  `status` int DEFAULT '1' COMMENT '状态：1-正常，0-禁用',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_username` (`username`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='系统管理员表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sys_admin`
--

/*!40000 ALTER TABLE `sys_admin` DISABLE KEYS */;
INSERT INTO `sys_admin` VALUES (1,'admin','123456','13800138000','2025-10-29 00:00:00',NULL,1);
/*!40000 ALTER TABLE `sys_admin` ENABLE KEYS */;

--
-- Table structure for table `sys_user`
--

DROP TABLE IF EXISTS `sys_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_user` (
  `user_id` bigint NOT NULL AUTO_INCREMENT COMMENT '用户ID（主键）',
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '用户名（登录用，唯一）',
  `password` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '密码（BCrypt加密）',
  `real_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '真实姓名',
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '手机号',
  `role_type` int NOT NULL COMMENT '角色类型：1-农户，2-飞手，3-机主',
  `audit_status` int DEFAULT NULL COMMENT '审核状态：0-待审核，1-通过，2-拒绝（仅飞手/机主有值）',
  `avatar` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '头像URL',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `last_login_time` datetime DEFAULT NULL COMMENT '最后登录时间',
  `status` int DEFAULT '1' COMMENT '用户状态（1-正常，0-禁用）',
  `is_deleted` int DEFAULT '0' COMMENT '逻辑删除：0-正常，1-删除',
  `balance` double NOT NULL DEFAULT '0' COMMENT '余额',
  `address` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '位置',
  `planting_type` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '农户独有，种植类型',
  PRIMARY KEY (`user_id`) USING BTREE,
  UNIQUE KEY `uk_phone` (`phone`) USING BTREE,
  UNIQUE KEY `uk_username` (`username`) USING BTREE,
  KEY `idx_role_type` (`role_type`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='系统用户表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sys_user`
--

/*!40000 ALTER TABLE `sys_user` DISABLE KEYS */;
INSERT INTO `sys_user` VALUES (12,'Test','$2a$10$ONeCYFqeoJcWL9pu7u1HGe/Tr7YxxwL2kNkyfkjDvHsmO7ZIiUylK','Test-name','13822112837',3,0,NULL,'2026-04-06 17:49:00','2026-04-06 19:50:16',1,0,0,NULL,NULL);
/*!40000 ALTER TABLE `sys_user` ENABLE KEYS */;

--
-- Table structure for table `system_config`
--

DROP TABLE IF EXISTS `system_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `system_config` (
  `config_id` bigint NOT NULL AUTO_INCREMENT,
  `config_key` varchar(100) NOT NULL,
  `config_value` varchar(500) DEFAULT NULL,
  `config_desc` varchar(255) DEFAULT NULL,
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`config_id`),
  UNIQUE KEY `uk_config_key` (`config_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='System config table';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `system_config`
--

/*!40000 ALTER TABLE `system_config` DISABLE KEYS */;
/*!40000 ALTER TABLE `system_config` ENABLE KEYS */;

--
-- Table structure for table `t_device_operate_log`
--

DROP TABLE IF EXISTS `t_device_operate_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `t_device_operate_log` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '日志ID（主键）',
  `device_id` bigint NOT NULL COMMENT '设备ID',
  `operator_id` bigint DEFAULT NULL COMMENT '操作员ID（关联sys_user.user_id）',
  `before_status` int DEFAULT NULL COMMENT '操作前状态',
  `after_status` int DEFAULT NULL COMMENT '操作后状态',
  `operate_type` int DEFAULT NULL COMMENT '操作类型（1：状态变更 2：绑定飞手 3：解绑飞手 4：维护记录）',
  `remark` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '操作备注',
  `operate_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
  `operate_ip` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '操作IP',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_device_id` (`device_id`) USING BTREE,
  KEY `idx_operator_id` (`operator_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='设备操作日志表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `t_device_operate_log`
--

/*!40000 ALTER TABLE `t_device_operate_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `t_device_operate_log` ENABLE KEYS */;

--
-- Table structure for table `transaction_record`
--

DROP TABLE IF EXISTS `transaction_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `transaction_record` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '交易记录ID（主键）',
  `user_id` bigint NOT NULL COMMENT '用户ID（关联sys_user.user_id）',
  `amount` decimal(15,2) NOT NULL COMMENT '交易金额',
  `transaction_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '交易类型（INCOME-收入 EXPENSE-支出）',
  `status` int NOT NULL DEFAULT '1' COMMENT '状态（1-成功 0-失败）',
  `description` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '交易描述',
  `related_demand_id` bigint DEFAULT NULL COMMENT '关联订单ID',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_user_id` (`user_id`) USING BTREE,
  KEY `idx_transaction_type` (`transaction_type`) USING BTREE,
  KEY `idx_create_time` (`create_time`) USING BTREE,
  KEY `idx_related_order_id` (`related_demand_id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='用户交易记录表（收支明细）';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `transaction_record`
--

/*!40000 ALTER TABLE `transaction_record` DISABLE KEYS */;
/*!40000 ALTER TABLE `transaction_record` ENABLE KEYS */;

--
-- Table structure for table `user_flyer`
--

DROP TABLE IF EXISTS `user_flyer`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_flyer` (
  `flyer_id` bigint(20) unsigned zerofill NOT NULL AUTO_INCREMENT COMMENT '飞手信息ID（主键）',
  `user_id` bigint NOT NULL COMMENT '关联用户ID（关联sys_user.user_id）',
  `user_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '用户名（冗余，方便查询）',
  `license_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '执照类型（如：AOPA证书、CAAC证书）',
  `license_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '执照编号',
  `license_url` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '执照文件URL（OSS存储路径）',
  `insurance_no` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '保险编号',
  `insurance_url` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '保险文件URL（OSS存储路径）',
  `skill_level` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '技能等级：喷洒认证、巡检认证、全能认证',
  `location` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '所在位置（经纬度，格式：lat,lon）',
  `reputation` decimal(5,2) DEFAULT '50.00' COMMENT '信誉分（0-100，初始50）',
  `price_per_acre` decimal(10,2) DEFAULT '100.00' COMMENT '每亩作业价格（单位：元）',
  `is_free` int DEFAULT '1' COMMENT '是否空闲：0-忙碌、1-空闲',
  `audit_status` int DEFAULT '0' COMMENT '审核状态：0-待审核、1-通过、2-拒绝',
  `audit_time` datetime DEFAULT NULL COMMENT '审核时间',
  `audit_result` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '审核结果（冗余，便于展示）',
  `audit_remark` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '审核不通过原因',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `qualifications` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '资质',
  `credit_score` int DEFAULT '0' COMMENT '信用分（初始0）',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间（自动填充）',
  `is_deleted` int DEFAULT '0' COMMENT '逻辑删除：0-正常、1-删除',
  `introduction` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '飞手简介',
  `experience` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '飞龄',
  `avatar` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '头像url',
  `completed_orders` int DEFAULT '0' COMMENT '完成订单数量',
  `total_score` decimal(3,2) DEFAULT '0.00',
  `star_level` int DEFAULT '0',
  `evaluation_count` int DEFAULT '0',
  `positive_rate` decimal(5,2) DEFAULT '0.00',
  `complaint_count` int DEFAULT '0',
  `credit_status` int DEFAULT '0',
  PRIMARY KEY (`flyer_id`) USING BTREE,
  UNIQUE KEY `uk_user_id` (`user_id`) USING BTREE,
  KEY `idx_audit_status` (`audit_status`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='飞手信息表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_flyer`
--

/*!40000 ALTER TABLE `user_flyer` DISABLE KEYS */;
/*!40000 ALTER TABLE `user_flyer` ENABLE KEYS */;

--
-- Table structure for table `user_owner`
--

DROP TABLE IF EXISTS `user_owner`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user_owner` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '机主表主键',
  `user_id` bigint NOT NULL COMMENT '关联用户ID（关联sys_user.user_id）',
  `real_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '真实姓名',
  `license_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '执照类型',
  `license_number` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '执照编号',
  `license_urls` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '执照文件URLs（多个用逗号分隔）',
  `device_total` int DEFAULT '0' COMMENT '设备总数',
  `available_device_count` int DEFAULT '0' COMMENT '可用设备数',
  `credit_score` int DEFAULT '0' COMMENT '信用分',
  `common_area` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '常用作业区域',
  `audit_status` int DEFAULT '0' COMMENT '审核状态：0-待审核、1-通过、2-拒绝',
  `auditor_id` bigint DEFAULT NULL COMMENT '审核人ID',
  `audit_time` datetime DEFAULT NULL COMMENT '审核时间',
  `reject_reason` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '拒绝原因',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `is_deleted` int DEFAULT '0' COMMENT '逻辑删除：0-正常、1-删除',
  `avatar` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '资质证（照片）',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_user_id` (`user_id`) USING BTREE,
  KEY `idx_audit_status` (`audit_status`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='机主信息表（无人机设备拥有者）';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user_owner`
--

/*!40000 ALTER TABLE `user_owner` DISABLE KEYS */;
INSERT INTO `user_owner` VALUES (2,12,NULL,NULL,NULL,NULL,0,0,0,NULL,0,NULL,NULL,NULL,'2026-04-06 17:49:00',NULL,0,NULL);
/*!40000 ALTER TABLE `user_owner` ENABLE KEYS */;

--
-- Dumping routines for database 'noperson'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-04-08 19:26:51
