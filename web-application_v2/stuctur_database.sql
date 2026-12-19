-- MariaDB dump 10.19  Distrib 10.4.32-MariaDB, for Win64 (AMD64)
--
-- Host: localhost    Database: data_manager
-- ------------------------------------------------------
-- Server version	10.4.32-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `archive_data`
--

DROP TABLE IF EXISTS `archive_data`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `archive_data` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `source_table` varchar(20) NOT NULL,
  `source_id` bigint(20) unsigned NOT NULL,
  `nama` varchar(150) NOT NULL,
  `nik` varchar(32) NOT NULL,
  `tempat_lahir` varchar(100) DEFAULT '',
  `tanggal_lahir` date DEFAULT NULL,
  `gender` varchar(20) DEFAULT NULL,
  `alamat` varchar(250) DEFAULT NULL,
  `total_count_before_archive` bigint(20) unsigned NOT NULL DEFAULT 0,
  `archived_by` int(10) unsigned NOT NULL,
  `archived_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_archive_date` (`archived_at`),
  KEY `idx_archive_source` (`source_table`,`source_id`),
  KEY `fk_archive_user` (`archived_by`),
  CONSTRAINT `fk_archive_user` FOREIGN KEY (`archived_by`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `data_deleted`
--

DROP TABLE IF EXISTS `data_deleted`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `data_deleted` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `source_table` varchar(50) NOT NULL,
  `source_id` bigint(20) NOT NULL,
  `nama` varchar(150) NOT NULL,
  `nik` varchar(32) NOT NULL,
  `tempat_lahir` varchar(150) DEFAULT NULL,
  `tanggal_lahir` date DEFAULT NULL,
  `gender` varchar(25) DEFAULT NULL,
  `alamat` varchar(250) DEFAULT NULL,
  `deletion_reason` varchar(100) NOT NULL,
  `deleted_by` int(11) NOT NULL,
  `deleted_by_name` varchar(150) NOT NULL,
  `deleted_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_deleted_at` (`deleted_at`),
  KEY `idx_deleted_by` (`deleted_by`),
  KEY `idx_source_table` (`source_table`),
  KEY `idx_nik` (`nik`)
) ENGINE=InnoDB AUTO_INCREMENT=805 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `historic_data`
--

DROP TABLE IF EXISTS `historic_data`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `historic_data` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `data_table` varchar(20) NOT NULL,
  `data_id` bigint(20) unsigned NOT NULL,
  `nama_snapshot` varchar(150) NOT NULL,
  `nik_snapshot` varchar(32) NOT NULL DEFAULT '',
  `user_id` int(10) unsigned NOT NULL,
  `used_at` datetime NOT NULL DEFAULT current_timestamp(),
  `archived_at` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_used_month` (`used_at`),
  KEY `idx_used_data` (`data_table`,`data_id`),
  KEY `idx_used_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `pb`
--

DROP TABLE IF EXISTS `pb`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pb` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(150) NOT NULL,
  `nik` varchar(32) NOT NULL,
  `tempat_lahir` varchar(100) DEFAULT '',
  `tanggal_lahir` date DEFAULT NULL,
  `gender` varchar(25) DEFAULT NULL,
  `alamat` varchar(250) DEFAULT NULL,
  `shuffle_order` bigint(20) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_pmk_shuffle` (`shuffle_order`),
  KEY `idx_pmk_nik` (`nik`)
) ENGINE=InnoDB AUTO_INCREMENT=464 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `pmk`
--

DROP TABLE IF EXISTS `pmk`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pmk` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(150) NOT NULL,
  `nik` varchar(32) NOT NULL,
  `tempat_lahir` varchar(100) DEFAULT '',
  `tanggal_lahir` date DEFAULT NULL,
  `gender` varchar(25) DEFAULT NULL,
  `alamat` varchar(250) DEFAULT NULL,
  `shuffle_order` bigint(20) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_pmk_shuffle` (`shuffle_order`),
  KEY `idx_pmk_nik` (`nik`)
) ENGINE=InnoDB AUTO_INCREMENT=1474 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `pmk_v1`
--

DROP TABLE IF EXISTS `pmk_v1`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `pmk_v1` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(150) NOT NULL,
  `nik` varchar(32) NOT NULL,
  `tempat_lahir` varchar(100) DEFAULT '',
  `tanggal_lahir` date DEFAULT NULL,
  `gender` varchar(25) DEFAULT NULL,
  `shuffle_order` bigint(20) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_pmk_shuffle` (`shuffle_order`),
  KEY `idx_pmk_nik` (`nik`)
) ENGINE=InnoDB AUTO_INCREMENT=1474 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `sbk`
--

DROP TABLE IF EXISTS `sbk`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `sbk` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(150) NOT NULL,
  `nik` varchar(32) NOT NULL,
  `tempat_lahir` varchar(100) DEFAULT '',
  `tanggal_lahir` date DEFAULT NULL,
  `gender` varchar(25) DEFAULT NULL,
  `alamat` varchar(250) DEFAULT NULL,
  `shuffle_order` bigint(20) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_pmk_shuffle` (`shuffle_order`),
  KEY `idx_pmk_nik` (`nik`)
) ENGINE=InnoDB AUTO_INCREMENT=520 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `serumpun`
--

DROP TABLE IF EXISTS `serumpun`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `serumpun` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `nama` varchar(150) NOT NULL,
  `nik` varchar(32) NOT NULL,
  `tempat_lahir` varchar(100) DEFAULT '',
  `tanggal_lahir` date DEFAULT NULL,
  `gender` varchar(25) DEFAULT NULL,
  `alamat` varchar(250) DEFAULT NULL,
  `shuffle_order` bigint(20) NOT NULL DEFAULT 0,
  `created_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_pmk_shuffle` (`shuffle_order`),
  KEY `idx_pmk_nik` (`nik`)
) ENGINE=InnoDB AUTO_INCREMENT=3384 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `used_data`
--

DROP TABLE IF EXISTS `used_data`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `used_data` (
  `id` bigint(20) unsigned NOT NULL AUTO_INCREMENT,
  `data_table` varchar(20) NOT NULL,
  `data_id` bigint(20) unsigned NOT NULL,
  `nama_snapshot` varchar(150) NOT NULL,
  `nik_snapshot` varchar(32) NOT NULL DEFAULT '',
  `user_id` int(10) unsigned NOT NULL,
  `used_at` datetime NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `idx_used_month` (`used_at`),
  KEY `idx_used_data` (`data_table`,`data_id`),
  KEY `idx_used_user` (`user_id`),
  CONSTRAINT `fk_used_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=1191 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `users` (
  `id` int(10) unsigned NOT NULL AUTO_INCREMENT,
  `nama` varchar(100) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `nama` (`nama`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-19 23:27:50
