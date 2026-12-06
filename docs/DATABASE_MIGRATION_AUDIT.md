# SkillSwap AI – MongoDB to Supabase PostgreSQL Migration Audit

**Date:** 2026-12-06  
**Project:** `C:\Ravi\skillswapper\skillswap-ai`

---

## 1. Existing MongoDB Architecture
- **Driver & Lifecycle:** `motor.motor_asyncio` (`AsyncIOMotorClient`) managed in `backend/app/core/database.py` via `db_manager` and exposed through `DatabaseService.get_db()` in `backend/app/services/database_service.py`.
- **Primary Keys:** BSON `ObjectId` converted to/from `str` across all models and services.
- **Query Patterns:** Direct `find`, `find_one`, `insert_one`, `update_one`, `delete_many` calls across 19 service modules, with Python-side filtering/sorting for many queries and `InMemoryDB` double in `backend/tests/conftest.py`.

---

## 2. Collection Inventory & Relational Mapping

| MongoDB Collection | Target PostgreSQL Table(s) | Key Constraints / Relationships |
|---|---|---|
| `users` | `users` | `id` (UUID PK), `email` (unique), `role`, `account_status`, `tokens_valid_after` |
| `profiles` | `user_profiles` | `user_id` (UUID FK -> `users.id`, unique), JSONB arrays for onboarding fields |
| `revoked_tokens` | `revoked_tokens` | `jti` (unique), `expires_at` (indexed) |
| `password_resets` | `password_resets` | `token_hash` (unique), `user_id` (FK -> `users.id`), `expires_at` |
| `skills` | `skills` | `normalized_name` (unique), `category` (indexed), `submitted_by` (FK -> `users.id`) |
| `saved_skills` | `saved_skills` | Unique `(user_id, skill_id)` FKs |
| `courses` | `courses` | `slug` (unique), `instructor_id` (FK -> `users.id`), `skill_id` (FK -> `skills.id`), JSONB `sections` |
| `enrollments` | `enrollments` | Unique `(user_id, course_id)` FKs |
| `saved_courses` | `saved_courses` | Unique `(user_id, course_id)` FKs |
| `reviews` | `course_reviews` | Unique `(user_id, course_id)` FKs |
| `quizzes`, `quiz_attempts` | `quizzes`, `quiz_attempts` | `course_id` FK, `quiz_id` + `user_id` FKs |
| `assignments`, `assignment_submissions` | `assignments`, `assignment_submissions` | `course_id` FK, `assignment_id` + `user_id` FKs |
| `skill_match_preferences` | `exchange_preferences` | `user_id` (unique FK) |
| `match_recommendations` | `exchange_matches` | `participant_ids` (JSONB/ARRAY), `status` |
| `exchange_groups` | `exchange_cycles` | `participant_ids`, `edges`, `status` |
| `exchange_sessions` | `exchange_sessions` | `exchange_id`, `participant_ids`, `status` |
| `exchange_feedback` | `exchange_feedback` | Unique `(exchange_id, user_id)` |
| `ai_conversations`, `ai_messages` | `ai_conversations`, `ai_messages` | `user_id` FK, `conversation_id` FK cascade |
| `ai_usage_logs` | `ai_usage_logs` | `user_id` FK, `created_at` indexed |
| `learning_roadmaps` | `learning_roadmaps` | `user_id` FK, `milestones` JSONB |
| `ai_quizzes`, `ai_quiz_attempts` | `ai_quizzes`, `ai_quiz_attempts` | `user_id` FK, `quiz_id` FK |
| `communities`, `community_members` | `communities`, `community_members` | `slug` unique; unique `(community_id, user_id)` |
| `community_posts`, `community_comments`, `community_reactions` | `community_posts`, `community_comments`, `community_reactions` | FKs with cascade; unique `(post_id, user_id, reaction_type)` |
| `mentorship_profiles`, `mentorship_requests`, `mentorship_relationships` | `mentorship_profiles`, `mentorship_requests`, `mentorship_relationships` | `user_id` / `mentor_id` / `learner_id` FKs |
| `learning_sessions` | `learning_sessions` | `creator_id` FK, `participant_ids`, `scheduled_start/end` |
| `message_conversations`, `messages` | `message_conversations`, `messages` | `conversation_id` FK cascade |
| `notifications` | `notifications` | `user_id` FK |
| `user_blocks`, `content_reports`, `moderation_logs` | `user_blocks`, `content_reports`, `moderation_logs` | Unique `(blocker_id, blocked_id)` |
| `learning_activity`, `skill_progress` | `learning_activities`, `skill_progress` | `(user_id, occurred_at)` index; unique `(user_id, skill_id)` |
| `achievements`, `user_achievements` | `achievements`, `user_achievements` | `achievement_key` unique; unique `(user_id, achievement_key)` |
| `certificates`, `certificate_audit_logs` | `certificates`, `certificate_audit_logs` | `certificate_id` & `verification_code` unique |
| `admin_audit_logs`, `platform_settings` | `admin_audit_logs`, `platform_settings` | Append-only `audit_id` unique; `setting_key` unique |

---

## 3. Database-Dependent Modules (25 Files)
- Core: `app/core/database.py`, `app/services/database_service.py`, `app/routes/health.py`
- Models/Schemas: `app/models/course.py`, `app/models/profile.py`, `app/schemas/matching.py`
- Services: `auth_service.py`, `profile_service.py`, `dashboard_service.py`, `skill_service.py`, `course_service.py`, `matching_service.py`, `ai_service.py`, `community_service.py`, `mentorship_service.py`, `messaging_service.py`, `notification_service.py`, `learning_activity_service.py`, `learning_analytics_service.py`, `skill_progress_service.py`, `achievement_service.py`, `certificate_service.py`, `admin_service.py`, `audit_service.py`, `platform_settings_service.py`

---

## 4. Migration Strategy & Breaking-Change Mitigation
- **ID Compatibility:** Replace `ObjectId.is_valid(raw)` with `uuid.UUID(raw)` validation (`_uuid()` helper) while keeping all API JSON fields (`id`, `user_id`, `course_id`, etc.) as strings so frontend contracts remain 100% unchanged.
- **Deterministic ObjectId -> UUID Mapping:** `migrate_mongodb_to_postgres.py` uses `uuid.uuid5(NAMESPACE_DNS, f"skillswap-oid:{oid}")` so every BSON `ObjectId` maps deterministically to the same UUID across collections and re-runs.
- **Alembic Async Migrations:** All DDL managed via Alembic (`backend/app/db/migrations/`) with `upgrade()` / `downgrade()`, never `drop_all()`.
