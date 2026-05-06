-- --------------------------------------------------------
-- 主机:                           127.0.0.1
-- 服务器版本:                        8.0.45 - MySQL Community Server - GPL
-- 服务器操作系统:                      Win64
-- HeidiSQL 版本:                  12.16.0.7229
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;


-- 导出 noperson 的数据库结构
CREATE DATABASE IF NOT EXISTS `noperson` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `noperson`;

-- 导出  表 noperson.ai_diagnosis_history 结构
CREATE TABLE IF NOT EXISTS `ai_diagnosis_history` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '诊断记录ID（主键）',
  `user_id` bigint NOT NULL COMMENT '农户用户ID（关联sys_user.user_id）',
  `crop_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '作物类型',
  `image_url` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '诊断图片URL',
  `disease_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '病虫害名称',
  `confidence` int NOT NULL COMMENT '置信度（0-100）',
  `recommended_pesticide` varchar(500) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '推荐农药',
  `control_measures` varchar(2000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '防治措施',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '诊断时间',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_user_id` (`user_id`) USING BTREE,
  KEY `idx_create_time` (`create_time` DESC) USING BTREE,
  CONSTRAINT `fk_diagnosis_user` FOREIGN KEY (`user_id`) REFERENCES `sys_user` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='AI诊断历史记录表';

-- 数据导出被取消选择。

-- 导出  表 noperson.banner 结构
CREATE TABLE IF NOT EXISTS `banner` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '轮播图ID（主键）',
  `title` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '轮播图标题',
  `image_url` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '轮播图图片URL',
  `type` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '用户类型：farmer(农户) 或 flyer(飞手)',
  `sort` int NOT NULL DEFAULT '0' COMMENT '排序，数字越小越靠前',
  `status` int NOT NULL DEFAULT '1' COMMENT '状态：0-禁用 1-启用',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_type` (`type`) USING BTREE,
  KEY `idx_status` (`status`) USING BTREE,
  KEY `idx_sort` (`sort`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='轮播图表';

-- 数据导出被取消选择。

-- 导出  表 noperson.conversation 结构
CREATE TABLE IF NOT EXISTS `conversation` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user1_id` varchar(64) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL COMMENT '用户1ID',
  `user2_id` varchar(64) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL COMMENT '用户2ID',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
  `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_users` (`user1_id`,`user2_id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=armscii8 ROW_FORMAT=DYNAMIC;

-- 数据导出被取消选择。

-- 导出  表 noperson.demand 结构
CREATE TABLE IF NOT EXISTS `demand` (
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
  `latitude` double DEFAULT NULL COMMENT '??????',
  `longitude` double DEFAULT NULL COMMENT '??????',
  PRIMARY KEY (`demand_id`) USING BTREE,
  KEY `idx_farmer_id` (`farmer_id`) USING BTREE,
  KEY `idx_flyer_id` (`flyer_id`) USING BTREE,
  KEY `idx_status` (`status`) USING BTREE,
  KEY `idx_payment_status` (`payment_status`) USING BTREE,
  KEY `idx_payment_time` (`payment_time`) USING BTREE,
  KEY `idx_payment_method` (`payment_method`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=70 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='喷洒需求表';

-- 数据导出被取消选择。

-- 导出  表 noperson.demand_feedback 结构
CREATE TABLE IF NOT EXISTS `demand_feedback` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT 'Feedback ID',
  `demand_id` bigint NOT NULL COMMENT 'Demand ID',
  `farmer_id` bigint NOT NULL COMMENT 'Farmer ID',
  `farmer_name` varchar(100) NOT NULL COMMENT 'Farmer name',
  `flyer_id` bigint NOT NULL COMMENT 'Flyer ID',
  `flyer_name` varchar(100) NOT NULL COMMENT 'Flyer name',
  `feedback_type` varchar(50) NOT NULL COMMENT 'Feedback type',
  `feedback_content` text COMMENT 'Feedback content',
  `feedback_images` text COMMENT '??????URLs????????????',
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
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='Demand feedback table';

-- 数据导出被取消选择。

-- 导出  表 noperson.device_activity 结构
CREATE TABLE IF NOT EXISTS `device_activity` (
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

-- 数据导出被取消选择。

-- 导出  表 noperson.device_maintain_record 结构
CREATE TABLE IF NOT EXISTS `device_maintain_record` (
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

-- 数据导出被取消选择。

-- 导出  表 noperson.device_rental 结构
CREATE TABLE IF NOT EXISTS `device_rental` (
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
) ENGINE=InnoDB AUTO_INCREMENT=43 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='设备租借记录表';

-- 数据导出被取消选择。

-- 导出  表 noperson.drone_device 结构
CREATE TABLE IF NOT EXISTS `drone_device` (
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
  `hourly_rent` decimal(10,2) DEFAULT NULL COMMENT '每小时租金（元/小时）',
  PRIMARY KEY (`device_id`) USING BTREE,
  UNIQUE KEY `uk_device_no` (`device_no`) USING BTREE,
  KEY `idx_owner_id` (`owner_id`) USING BTREE,
  KEY `idx_status` (`status`) USING BTREE,
  KEY `idx_current_flyer_id` (`flyer_id`) USING BTREE,
  KEY `idx_rental_status` (`rental_status`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='无人机设备表';

-- 数据导出被取消选择。

-- 导出  表 noperson.evaluation_record 结构
CREATE TABLE IF NOT EXISTS `evaluation_record` (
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

-- 数据导出被取消选择。

-- 导出  表 noperson.farmer_favorite_address 结构
CREATE TABLE IF NOT EXISTS `farmer_favorite_address` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '涓婚敭ID',
  `farmer_id` bigint NOT NULL COMMENT '鍐滄埛ID锛堝叧鑱攕ys_user.user_id锛',
  `order_type` int NOT NULL COMMENT '闇?眰绫诲瀷锛?-鍠锋磼锛?-宸℃?',
  `land_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '鍦板潡鍚嶇О',
  `land_boundary` varchar(1000) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '鍦板潡杈圭晫锛堢粡绾?害锛',
  `crop_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '浣滅墿绫诲瀷',
  `land_location` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '鍦板潡浣嶇疆',
  `land_area` bigint NOT NULL COMMENT '鍦板潡闈㈢Н锛堜憨锛',
  `pest_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '鐥呰櫕瀹崇被鍨嬶紙浠呭柗娲掗渶姹傛湁锛',
  `inspection_purpose` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '宸℃?鐩?殑锛堜粎宸℃?闇?眰鏈夛級',
  `expected_resolution` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci DEFAULT NULL COMMENT '鏈熸湜鍒嗚鲸鐜囷紙浠呭贰妫?渶姹傛湁锛',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '鍒涘缓鏃堕棿',
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '鏇存柊鏃堕棿',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_farmer_order_type` (`farmer_id`,`order_type`) USING BTREE,
  CONSTRAINT `fk_farmer_address` FOREIGN KEY (`farmer_id`) REFERENCES `sys_user` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='鍐滄埛甯哥敤鍦板潃琛';

-- 数据导出被取消选择。

-- 导出  表 noperson.flyer_evaluation 结构
CREATE TABLE IF NOT EXISTS `flyer_evaluation` (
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
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 数据导出被取消选择。

-- 导出  表 noperson.message 结构
CREATE TABLE IF NOT EXISTS `message` (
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
) ENGINE=InnoDB AUTO_INCREMENT=98 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='用户消息表';

-- 数据导出被取消选择。

-- 导出  表 noperson.notification 结构
CREATE TABLE IF NOT EXISTS `notification` (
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
) ENGINE=InnoDB AUTO_INCREMENT=29 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='通知表';

-- 数据导出被取消选择。

-- 导出  表 noperson.payment_log 结构
CREATE TABLE IF NOT EXISTS `payment_log` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL,
  `order_id` varchar(50) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `order_type` varchar(20) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `status` varchar(20) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `payment_method` varchar(20) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `transaction_id` varchar(100) CHARACTER SET armscii8 COLLATE armscii8_general_ci DEFAULT NULL,
  `create_time` datetime NOT NULL,
  `remark` varchar(200) CHARACTER SET armscii8 COLLATE armscii8_general_ci DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_order_id` (`order_id`) USING BTREE,
  KEY `idx_user_id` (`user_id`) USING BTREE,
  KEY `idx_create_time` (`create_time`) USING BTREE,
  CONSTRAINT `payment_log_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `sys_user` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=armscii8 ROW_FORMAT=DYNAMIC;

-- 数据导出被取消选择。

-- 导出  表 noperson.payment_order 结构
CREATE TABLE IF NOT EXISTS `payment_order` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `order_id` varchar(50) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `order_type` varchar(20) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `user_id` bigint NOT NULL,
  `amount` decimal(10,2) NOT NULL,
  `payment_method` varchar(20) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `out_trade_no` varchar(100) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `status` varchar(20) CHARACTER SET armscii8 COLLATE armscii8_general_ci NOT NULL,
  `create_time` datetime NOT NULL,
  `pay_time` datetime DEFAULT NULL,
  `refund_time` datetime DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_order_id` (`order_id`) USING BTREE,
  KEY `idx_order_type` (`order_type`) USING BTREE,
  KEY `idx_out_trade_no` (`out_trade_no`) USING BTREE,
  KEY `idx_user_id` (`user_id`) USING BTREE,
  CONSTRAINT `payment_order_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `sys_user` (`user_id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=armscii8 ROW_FORMAT=DYNAMIC;

-- 数据导出被取消选择。

-- 导出  表 noperson.settlement_record 结构
CREATE TABLE IF NOT EXISTS `settlement_record` (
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

-- 数据导出被取消选择。

-- 导出  表 noperson.sys_admin 结构
CREATE TABLE IF NOT EXISTS `sys_admin` (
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

-- 数据导出被取消选择。

-- 导出  表 noperson.sys_user 结构
CREATE TABLE IF NOT EXISTS `sys_user` (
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
) ENGINE=InnoDB AUTO_INCREMENT=36 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='系统用户表';

-- 数据导出被取消选择。

-- 导出  表 noperson.system_config 结构
CREATE TABLE IF NOT EXISTS `system_config` (
  `config_id` bigint NOT NULL AUTO_INCREMENT,
  `config_key` varchar(100) NOT NULL,
  `config_value` varchar(500) DEFAULT NULL,
  `config_desc` varchar(255) DEFAULT NULL,
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
  `update_time` datetime DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`config_id`),
  UNIQUE KEY `uk_config_key` (`config_key`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='System config table';

-- 数据导出被取消选择。

-- 导出  表 noperson.t_device_operate_log 结构
CREATE TABLE IF NOT EXISTS `t_device_operate_log` (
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

-- 数据导出被取消选择。

-- 导出  表 noperson.transaction_record 结构
CREATE TABLE IF NOT EXISTS `transaction_record` (
  `id` bigint NOT NULL AUTO_INCREMENT COMMENT '交易记录ID（主键）',
  `user_id` bigint NOT NULL COMMENT '用户ID（关联sys_user.user_id）',
  `amount` decimal(15,2) NOT NULL COMMENT '??????',
  `transaction_type` varchar(20) NOT NULL COMMENT '浜ゆ槗绫诲瀷锛欼NCOME锛堟敹鍏ワ級銆丒XPENSE锛堟敮鍑猴級銆丷ECHARGE锛堝厖鍊硷級銆乄ITHDRAW锛堟彁鐜帮級',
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
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='用户交易记录表（收支明细）';

-- 数据导出被取消选择。

-- 导出  表 noperson.user_flyer 结构
CREATE TABLE IF NOT EXISTS `user_flyer` (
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
  `completed_orders` int DEFAULT '0' COMMENT '?????????',
  `total_score` decimal(3,2) DEFAULT '0.00',
  `star_level` int DEFAULT '0',
  `evaluation_count` int DEFAULT '0',
  `positive_rate` decimal(5,2) DEFAULT '0.00',
  `complaint_count` int DEFAULT '0',
  `credit_status` int DEFAULT '0',
  PRIMARY KEY (`flyer_id`) USING BTREE,
  UNIQUE KEY `uk_user_id` (`user_id`) USING BTREE,
  KEY `idx_audit_status` (`audit_status`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='飞手信息表';

-- 数据导出被取消选择。

-- 导出  表 noperson.user_owner 结构
CREATE TABLE IF NOT EXISTS `user_owner` (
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
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci ROW_FORMAT=DYNAMIC COMMENT='机主信息表（无人机设备拥有者）';

-- 数据导出被取消选择。

/*!40103 SET TIME_ZONE=IFNULL(@OLD_TIME_ZONE, 'system') */;
/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IFNULL(@OLD_FOREIGN_KEY_CHECKS, 1) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40111 SET SQL_NOTES=IFNULL(@OLD_SQL_NOTES, 1) */;
