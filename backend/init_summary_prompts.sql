-- 初始化总结提示词模板表

-- 创建总结提示词模板表
CREATE TABLE IF NOT EXISTS `t_summary_prompt_template` (
    `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    `name` VARCHAR(200) NOT NULL COMMENT '模板名称',
    `section_title` VARCHAR(200) NOT NULL COMMENT '章节标题',
    `prompt_content` TEXT NOT NULL COMMENT '提示词内容',
    `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
    `sort_order` INT DEFAULT 0 COMMENT '默认排序',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='总结提示词模板表';

-- 创建用户总结提示词配置表
CREATE TABLE IF NOT EXISTS `t_user_summary_prompt_config` (
    `id` INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    `user_id` INT NOT NULL COMMENT '用户ID',
    `template_id` INT NOT NULL COMMENT '模板ID',
    `sort_order` INT DEFAULT 0 COMMENT '排序',
    `is_enabled` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`template_id`) REFERENCES `t_summary_prompt_template`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户总结提示词配置表';

-- 插入4个默认模板
INSERT INTO `t_summary_prompt_template` (`name`, `section_title`, `prompt_content`, `is_active`, `sort_order`) VALUES
('对话概述', '## 对话概述', '简要描述这次对话的主要内容，包括用户的查询需求、查询的数据表、查询方式等。', 1, 0),
('关键发现', '## 关键发现', '- **发现 1**：列出主要的数据发现和洞察\n- **发现 2**：基于查询结果的具体数据指标\n- **发现 3**：数据模式、趋势或异常情况', 1, 1),
('SQL 查询分析', '## SQL 查询分析', '- **查询类型**：分析使用的 SQL 查询类型（如分组聚合、多表连接、条件筛选等）\n- **查询目的**：说明查询的业务目的和价值', 1, 2),
('建议', '## 建议', '- **建议 1**：基于对话内容给出的第一条建议\n- **建议 2**：基于对话内容给出的第二条建议\n- **建议 3**：基于对话内容给出的第三条建议', 1, 3);
