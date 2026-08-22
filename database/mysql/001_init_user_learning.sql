-- Fish AI Exercises user and learning schema.
-- MySQL 8.0+. Safe to run repeatedly in a development database.

CREATE DATABASE IF NOT EXISTS ai_exercises
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE ai_exercises;

CREATE TABLE IF NOT EXISTS users (
  id CHAR(36) NOT NULL,
  wechat_openid_hash CHAR(64) NOT NULL,
  unionid_hash CHAR(64) NULL,
  nickname VARCHAR(64) NOT NULL DEFAULT '学习者',
  avatar_url VARCHAR(512) NULL,
  xp INT UNSIGNED NOT NULL DEFAULT 0,
  coins INT UNSIGNED NOT NULL DEFAULT 0,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  last_login_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  deleted_at DATETIME(3) NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_openid_hash (wechat_openid_hash),
  KEY ix_users_deleted_at (deleted_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS sessions (
  id CHAR(36) NOT NULL,
  user_id CHAR(36) NOT NULL,
  token_hash CHAR(64) NOT NULL,
  expires_at DATETIME(3) NOT NULL,
  revoked_at DATETIME(3) NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  last_used_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uq_sessions_token_hash (token_hash),
  KEY ix_sessions_user_id (user_id),
  KEY ix_sessions_expires_at (expires_at),
  CONSTRAINT fk_sessions_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS quiz_attempts (
  id CHAR(36) NOT NULL,
  user_id CHAR(36) NOT NULL,
  client_submission_id VARCHAR(100) NOT NULL,
  source_quiz_id VARCHAR(64) NOT NULL,
  title VARCHAR(100) NOT NULL,
  topic VARCHAR(2000) NOT NULL,
  source_type VARCHAR(32) NOT NULL DEFAULT 'text',
  question_snapshot JSON NOT NULL,
  status ENUM('passed', 'review', 'report_failed', 'deleted') NOT NULL,
  correct_count INT UNSIGNED NOT NULL,
  total_count INT UNSIGNED NOT NULL,
  accuracy DECIMAL(5,2) NOT NULL,
  xp_earned INT UNSIGNED NOT NULL DEFAULT 0,
  coins_earned INT UNSIGNED NOT NULL DEFAULT 0,
  duration_ms BIGINT UNSIGNED NOT NULL DEFAULT 0,
  started_at DATETIME(3) NULL,
  completed_at DATETIME(3) NOT NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uq_attempts_user_submission (user_id, client_submission_id),
  KEY ix_attempts_user_completed (user_id, completed_at),
  KEY ix_attempts_user_status (user_id, status),
  CONSTRAINT fk_attempts_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS answer_attempts (
  id CHAR(36) NOT NULL,
  attempt_id CHAR(36) NOT NULL,
  user_id CHAR(36) NOT NULL,
  question_id VARCHAR(64) NOT NULL,
  question_snapshot JSON NOT NULL,
  selected_answers JSON NOT NULL,
  correct_answers JSON NOT NULL,
  is_correct BOOLEAN NOT NULL,
  duration_ms INT UNSIGNED NOT NULL DEFAULT 0,
  answered_at DATETIME(3) NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_answers_attempt_question (attempt_id, question_id),
  KEY ix_answers_user_answered (user_id, answered_at),
  KEY ix_answers_user_question (user_id, question_id),
  CONSTRAINT fk_answers_attempt FOREIGN KEY (attempt_id) REFERENCES quiz_attempts (id) ON DELETE CASCADE,
  CONSTRAINT fk_answers_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS report_archives (
  id CHAR(36) NOT NULL,
  attempt_id CHAR(36) NOT NULL,
  user_id CHAR(36) NOT NULL,
  report_snapshot JSON NOT NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uq_reports_attempt (attempt_id),
  KEY ix_reports_user_created (user_id, created_at),
  CONSTRAINT fk_reports_attempt FOREIGN KEY (attempt_id) REFERENCES quiz_attempts (id) ON DELETE CASCADE,
  CONSTRAINT fk_reports_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS mistake_items (
  id CHAR(36) NOT NULL,
  user_id CHAR(36) NOT NULL,
  question_fingerprint CHAR(64) NOT NULL,
  latest_question_snapshot JSON NOT NULL,
  first_wrong_at DATETIME(3) NOT NULL,
  last_wrong_at DATETIME(3) NOT NULL,
  wrong_count INT UNSIGNED NOT NULL DEFAULT 0,
  correct_count INT UNSIGNED NOT NULL DEFAULT 0,
  status ENUM('reviewing', 'mastered', 'snoozed') NOT NULL DEFAULT 'reviewing',
  last_reviewed_at DATETIME(3) NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_mistakes_user_fingerprint (user_id, question_fingerprint),
  KEY ix_mistakes_user_status (user_id, status),
  CONSTRAINT fk_mistakes_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS study_plans (
  id CHAR(36) NOT NULL,
  user_id CHAR(36) NOT NULL,
  title VARCHAR(100) NOT NULL,
  target_question_count INT UNSIGNED NOT NULL DEFAULT 0,
  completed_question_count INT UNSIGNED NOT NULL DEFAULT 0,
  week_start DATE NOT NULL,
  reminder_enabled BOOLEAN NOT NULL DEFAULT FALSE,
  reminder_time TIME NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  updated_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uq_plans_user_week (user_id, week_start),
  CONSTRAINT fk_plans_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS study_tasks (
  id CHAR(36) NOT NULL,
  plan_id CHAR(36) NOT NULL,
  user_id CHAR(36) NOT NULL,
  task_type ENUM('mistake', 'knowledge_point') NOT NULL,
  reference_id VARCHAR(100) NOT NULL,
  title VARCHAR(200) NOT NULL,
  due_date DATE NOT NULL,
  status ENUM('pending', 'completed') NOT NULL DEFAULT 'pending',
  completed_at DATETIME(3) NULL,
  created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (id),
  UNIQUE KEY uq_tasks_plan_reference (plan_id, reference_id),
  KEY ix_tasks_user_due_status (user_id, due_date, status),
  CONSTRAINT fk_tasks_plan FOREIGN KEY (plan_id) REFERENCES study_plans (id) ON DELETE CASCADE,
  CONSTRAINT fk_tasks_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
