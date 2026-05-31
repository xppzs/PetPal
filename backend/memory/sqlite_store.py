"""
SQLite Store - Database schema and CRUD operations for pet memory.

Security Note: This implements an append-only memory system for audit safety.
- Episodes and messages are append-only (never deleted)
- Facts use soft-delete with audit trail (deactivated_at, deactivated_by)
- User profiles maintain version history for accountability
- All modifications are logged for traceability

Tables:
- episodes: Conversation episode summaries
- atomic_facts: Extracted facts about the user
- user_profile: Consolidated user knowledge (with version history)
- profile_history: Audit trail for profile changes
- relationships: Pet-to-pet relationship tracking
- foresight: Future predictions
- conversations: Raw conversation logs
- memory_audit_log: Track all memory modifications
- pet_growth: Durable XP and interaction statistics
"""

from __future__ import annotations

import json
import sqlite3
import time
import uuid
import logging
from pathlib import Path
from typing import Optional
from datetime import datetime, timedelta

from agents.growth import level_for_xp, reward_for_event

logger = logging.getLogger("petpal.memory.sqlite")


class SQLiteStore:
    """SQLite database manager for pet memory system."""

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            data_dir = Path(__file__).parent.parent / "data"
            data_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(data_dir / "memory.db")

        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()
        logger.info(f"SQLite store initialized at {db_path}")

        # Rebuild FTS5 indexes to populate with any existing data
        self._rebuild_fts_indexes()

    def _init_schema(self):
        """Create all tables if they don't exist."""
        self.conn.executescript("""
            -- Episode memory: conversation summaries
            CREATE TABLE IF NOT EXISTS episodes (
                id TEXT PRIMARY KEY,
                pet_id TEXT NOT NULL,
                timestamp REAL NOT NULL,
                summary TEXT NOT NULL,
                participants TEXT DEFAULT '[]',
                emotion_snapshot TEXT DEFAULT '{}',
                importance REAL DEFAULT 0.5,
                turn_count INTEGER DEFAULT 1,
                vector_id TEXT,
                created_at REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_episodes_pet_id ON episodes(pet_id);
            CREATE INDEX IF NOT EXISTS idx_episodes_timestamp ON episodes(timestamp);

            -- Atomic facts: extracted knowledge about user
            CREATE TABLE IF NOT EXISTS atomic_facts (
                id TEXT PRIMARY KEY,
                pet_id TEXT NOT NULL,
                fact TEXT NOT NULL,
                category TEXT DEFAULT 'general',
                confidence REAL DEFAULT 0.8,
                source_episode_id TEXT,
                created_at REAL NOT NULL,
                last_confirmed_at REAL,
                is_active INTEGER DEFAULT 1,
                deactivated_at REAL,
                deactivation_reason TEXT,
                vector_id TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_facts_pet_id ON atomic_facts(pet_id);
            CREATE INDEX IF NOT EXISTS idx_facts_category ON atomic_facts(category);

            -- User profile: consolidated user knowledge
            CREATE TABLE IF NOT EXISTS user_profile (
                pet_id TEXT PRIMARY KEY,
                profile_json TEXT NOT NULL DEFAULT '{}',
                updated_at REAL NOT NULL,
                version INTEGER DEFAULT 1
            );

            -- Profile history: audit trail for profile changes
            CREATE TABLE IF NOT EXISTS profile_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pet_id TEXT NOT NULL,
                profile_json TEXT NOT NULL,
                version INTEGER NOT NULL,
                changed_at REAL NOT NULL,
                change_reason TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_profile_history_pet_id ON profile_history(pet_id);

            -- Relationships: pet-to-pet dynamics
            CREATE TABLE IF NOT EXISTS relationships (
                pet_id_1 TEXT NOT NULL,
                pet_id_2 TEXT NOT NULL,
                friendship REAL DEFAULT 50.0,
                rivalry REAL DEFAULT 10.0,
                total_interactions INTEGER DEFAULT 0,
                last_interaction_at REAL DEFAULT 0,
                sentiment_history TEXT DEFAULT '[]',
                PRIMARY KEY (pet_id_1, pet_id_2)
            );

            -- Foresight: future predictions
            CREATE TABLE IF NOT EXISTS foresight (
                id TEXT PRIMARY KEY,
                pet_id TEXT NOT NULL,
                prediction TEXT NOT NULL,
                confidence REAL DEFAULT 0.5,
                time_range TEXT DEFAULT '',
                category TEXT DEFAULT 'general',
                created_at REAL NOT NULL,
                hit_count INTEGER DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_foresight_pet_id ON foresight(pet_id);

            -- Conversations: raw message logs
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                pet_id TEXT NOT NULL,
                sender TEXT NOT NULL,
                text TEXT NOT NULL,
                emotion TEXT DEFAULT '',
                timestamp REAL NOT NULL,
                session_id TEXT DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_conversations_pet_id ON conversations(pet_id);
            CREATE INDEX IF NOT EXISTS idx_conversations_timestamp ON conversations(timestamp);

            -- Memory audit log: track all modifications for accountability
            CREATE TABLE IF NOT EXISTS memory_audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                operation TEXT NOT NULL,
                table_name TEXT NOT NULL,
                record_id TEXT,
                pet_id TEXT,
                details TEXT,
                performed_by TEXT DEFAULT 'system'
            );
            CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON memory_audit_log(timestamp);
            CREATE INDEX IF NOT EXISTS idx_audit_pet_id ON memory_audit_log(pet_id);

            -- Durable progression: one local profile per pet
            CREATE TABLE IF NOT EXISTS pet_growth (
                pet_id TEXT PRIMARY KEY,
                xp INTEGER NOT NULL DEFAULT 0,
                interaction_count INTEGER NOT NULL DEFAULT 0,
                event_counts_json TEXT NOT NULL DEFAULT '{}',
                created_at REAL NOT NULL,
                last_interaction_at REAL
            );

            -- FTS5 full-text search virtual tables (Phase 3)
            CREATE VIRTUAL TABLE IF NOT EXISTS episodes_fts USING fts5(
                summary,
                content='episodes',
                content_rowid='rowid',
                tokenize='unicode61'
            );

            CREATE VIRTUAL TABLE IF NOT EXISTS facts_fts USING fts5(
                fact,
                content='atomic_facts',
                content_rowid='rowid',
                tokenize='unicode61'
            );

            -- Triggers to keep episodes_fts in sync
            CREATE TRIGGER IF NOT EXISTS episodes_ai AFTER INSERT ON episodes BEGIN
                INSERT INTO episodes_fts(rowid, summary) VALUES (new.rowid, new.summary);
            END;

            CREATE TRIGGER IF NOT EXISTS episodes_ad AFTER DELETE ON episodes BEGIN
                INSERT INTO episodes_fts(episodes_fts, rowid, summary) VALUES ('delete', old.rowid, old.summary);
            END;

            CREATE TRIGGER IF NOT EXISTS episodes_au AFTER UPDATE ON episodes BEGIN
                INSERT INTO episodes_fts(episodes_fts, rowid, summary) VALUES ('delete', old.rowid, old.summary);
                INSERT INTO episodes_fts(rowid, summary) VALUES (new.rowid, new.summary);
            END;

            -- Triggers to keep facts_fts in sync
            CREATE TRIGGER IF NOT EXISTS facts_ai AFTER INSERT ON atomic_facts BEGIN
                INSERT INTO facts_fts(rowid, fact) VALUES (new.rowid, new.fact);
            END;

            CREATE TRIGGER IF NOT EXISTS facts_ad AFTER DELETE ON atomic_facts BEGIN
                INSERT INTO facts_fts(facts_fts, rowid, fact) VALUES ('delete', old.rowid, old.fact);
            END;

            CREATE TRIGGER IF NOT EXISTS facts_au AFTER UPDATE ON atomic_facts BEGIN
                INSERT INTO facts_fts(facts_fts, rowid, fact) VALUES ('delete', old.rowid, old.fact);
                INSERT INTO facts_fts(rowid, fact) VALUES (new.rowid, new.fact);
            END;
        """)
        self.conn.commit()

    # ==================== Episodes ====================

    def save_episode(
        self,
        pet_id: str,
        summary: str,
        participants: list[str] = None,
        emotion_snapshot: dict = None,
        importance: float = 0.5,
        turn_count: int = 1,
    ) -> str:
        """Save a conversation episode."""
        episode_id = str(uuid.uuid4())
        now = time.time()

        self.conn.execute(
            """INSERT INTO episodes (id, pet_id, timestamp, summary, participants,
               emotion_snapshot, importance, turn_count, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                episode_id, pet_id, now, summary,
                json.dumps(participants or [], ensure_ascii=False),
                json.dumps(emotion_snapshot or {}, ensure_ascii=False),
                importance, turn_count, now,
            ),
        )
        self.conn.commit()
        logger.info(f"Saved episode {episode_id[:8]} for {pet_id}: {summary[:50]}")
        return episode_id

    def get_recent_episodes(self, pet_id: str, limit: int = 10) -> list[dict]:
        """Get recent episodes for a pet."""
        cursor = self.conn.execute(
            "SELECT * FROM episodes WHERE pet_id = ? ORDER BY timestamp DESC LIMIT ?",
            (pet_id, limit),
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_episodes_by_time_range(
        self, pet_id: str, hours: float = 24
    ) -> list[dict]:
        """Get episodes within a time range."""
        since = time.time() - hours * 3600
        cursor = self.conn.execute(
            "SELECT * FROM episodes WHERE pet_id = ? AND timestamp > ? ORDER BY timestamp DESC",
            (pet_id, since),
        )
        return [dict(row) for row in cursor.fetchall()]

    # ==================== Conversations ====================

    def save_message(
        self,
        pet_id: str,
        sender: str,
        text: str,
        emotion: str = "",
        session_id: str = "",
    ) -> str:
        """Save a raw conversation message."""
        msg_id = str(uuid.uuid4())
        now = time.time()

        self.conn.execute(
            """INSERT INTO conversations (id, pet_id, sender, text, emotion, timestamp, session_id)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (msg_id, pet_id, sender, text, emotion, now, session_id),
        )
        self.conn.commit()
        return msg_id

    def get_recent_messages(self, pet_id: str, limit: int = 50) -> list[dict]:
        """Get recent conversation messages."""
        cursor = self.conn.execute(
            "SELECT * FROM conversations WHERE pet_id = ? ORDER BY timestamp DESC LIMIT ?",
            (pet_id, limit),
        )
        rows = [dict(row) for row in cursor.fetchall()]
        rows.reverse()  # Chronological order
        return rows

    def get_message_count(self, pet_id: str) -> int:
        """Get total message count for a pet."""
        cursor = self.conn.execute(
            "SELECT COUNT(*) FROM conversations WHERE pet_id = ?",
            (pet_id,),
        )
        return cursor.fetchone()[0]

    # ==================== Atomic Facts ====================

    def save_fact(
        self,
        pet_id: str,
        fact: str,
        category: str = "general",
        confidence: float = 0.8,
        source_episode_id: str = None,
    ) -> str:
        """Save an atomic fact."""
        fact_id = str(uuid.uuid4())
        now = time.time()

        self.conn.execute(
            """INSERT INTO atomic_facts (id, pet_id, fact, category, confidence,
               source_episode_id, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (fact_id, pet_id, fact, category, confidence, source_episode_id, now),
        )
        self.conn.commit()
        return fact_id

    def get_facts(
        self, pet_id: str, category: str = None, limit: int = 50, active_only: bool = True
    ) -> list[dict]:
        """Get atomic facts for a pet."""
        query = "SELECT * FROM atomic_facts WHERE pet_id = ?"
        params: list = [pet_id]

        if active_only:
            query += " AND is_active = 1"
        if category:
            query += " AND category = ?"
            params.append(category)

        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        cursor = self.conn.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    def deactivate_fact(self, fact_id: str, reason: str = "not_specified", performed_by: str = "system"):
        """
        Mark a fact as inactive (soft-delete).

        This is a destructive operation that requires audit logging.
        The fact is not deleted but marked inactive with full audit trail.

        Args:
            fact_id: ID of the fact to deactivate
            reason: Why this fact is being deactivated (required for audit)
            performed_by: Who is performing this action (system/user/agent)
        """
        now = time.time()

        # Get fact details for audit log
        cursor = self.conn.execute(
            "SELECT pet_id, fact FROM atomic_facts WHERE id = ?",
            (fact_id,),
        )
        row = cursor.fetchone()
        if not row:
            logger.warning(f"Attempted to deactivate non-existent fact: {fact_id}")
            return

        pet_id = row["pet_id"]
        fact_text = row["fact"]

        # Soft-delete with audit trail
        self.conn.execute(
            """UPDATE atomic_facts
               SET is_active = 0, deactivated_at = ?, deactivation_reason = ?
               WHERE id = ?""",
            (now, reason, fact_id),
        )

        # Log the deactivation
        self._log_audit(
            operation="deactivate_fact",
            table_name="atomic_facts",
            record_id=fact_id,
            pet_id=pet_id,
            details=json.dumps({
                "fact_text": fact_text,
                "reason": reason,
                "deactivated_at": now,
            }, ensure_ascii=False),
            performed_by=performed_by,
        )

        self.conn.commit()
        logger.info(f"Deactivated fact {fact_id[:8]} for {pet_id}: {fact_text[:50]} (reason: {reason})")

    # ==================== FTS5 Full-Text Search ====================

    def search_episodes_fts(
        self, pet_id: str, query: str, limit: int = 10
    ) -> list[dict]:
        """
        Search episodes using FTS5 full-text search.

        For Chinese/CJK text, falls back to LIKE-based search since FTS5's
        unicode61 tokenizer treats consecutive CJK characters as a single token,
        making MATCH queries ineffective for sub-phrase CJK search.

        Args:
            pet_id: Filter by pet
            query: Search query (keywords)
            limit: Max results

        Returns:
            List of episode dicts with added rank column
        """
        if not query or not query.strip():
            return []

        # For CJK queries, FTS5 MATCH is ineffective because unicode61
        # treats consecutive CJK chars as one token. Use LIKE fallback.
        if self._has_cjk(query):
            return self._search_episodes_like(pet_id, query, limit)

        # Sanitize query for FTS5
        sanitized = self._sanitize_fts_query(query)
        if not sanitized:
            return self._search_episodes_like(pet_id, query, limit)

        try:
            cursor = self.conn.execute(
                """SELECT e.*, rank FROM episodes e
                   INNER JOIN episodes_fts fts ON e.rowid = fts.rowid
                   WHERE e.pet_id = ? AND episodes_fts MATCH ?
                   ORDER BY rank
                   LIMIT ?""",
                (pet_id, sanitized, limit),
            )
            return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.warning(f"FTS5 episode search failed (query='{sanitized}'): {e}")
            return self._search_episodes_like(pet_id, query, limit)

    def search_facts_fts(
        self, pet_id: str, query: str, limit: int = 10
    ) -> list[dict]:
        """
        Search atomic facts using FTS5 full-text search.

        For Chinese/CJK text, falls back to LIKE-based search since FTS5's
        unicode61 tokenizer treats consecutive CJK characters as a single token.

        Args:
            pet_id: Filter by pet
            query: Search query (keywords)
            limit: Max results

        Returns:
            List of fact dicts with added rank column
        """
        if not query or not query.strip():
            return []

        # For CJK queries, FTS5 MATCH is ineffective. Use LIKE fallback.
        if self._has_cjk(query):
            return self._search_facts_like(pet_id, query, limit)

        sanitized = self._sanitize_fts_query(query)
        if not sanitized:
            return self._search_facts_like(pet_id, query, limit)

        try:
            cursor = self.conn.execute(
                """SELECT f.*, rank FROM atomic_facts f
                   INNER JOIN facts_fts fts ON f.rowid = fts.rowid
                   WHERE f.pet_id = ? AND facts_fts MATCH ?
                   ORDER BY rank
                   LIMIT ?""",
                (pet_id, sanitized, limit),
            )
            return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.warning(f"FTS5 fact search failed (query='{sanitized}'): {e}")
            return self._search_facts_like(pet_id, query, limit)

    @staticmethod
    def _sanitize_fts_query(query: str) -> str:
        """
        Sanitize a user query for FTS5 and handle CJK text.

        FTS5 unicode61 tokenizer treats each CJK character as a separate token.
        We insert spaces between adjacent CJK characters so that multi-character
        Chinese queries match correctly (e.g., '咖啡' -> '咖 啡').

        Args:
            query: Raw user query string

        Returns:
            FTS5-safe query string
        """
        import re

        if not query or not query.strip():
            return ""

        # Remove characters that FTS5 treats as operators: * " ( ) ^ $
        sanitized = re.sub(r'[*"()^$]', '', query)
        # Collapse whitespace
        sanitized = re.sub(r'\s+', ' ', sanitized).strip()

        if not sanitized:
            return ""

        # Insert space after a CJK character if followed by another CJK character.
        # This ensures multi-character Chinese queries match individual tokens.
        # CJK range: 一-鿿 (CJK Unified Ideographs)
        sanitized = re.sub(
            r'([一-鿿])(?=[一-鿿])',
            r'\1 ',
            sanitized,
        )

        return sanitized

    # ==================== CJK-Aware FTS5 helpers ====================

    @staticmethod
    def _has_cjk(text: str) -> bool:
        """Check if text contains CJK (Chinese/Japanese/Korean) characters."""
        import re
        return bool(re.search(r'[一-鿿㐀-䶿]', text))

    def _search_episodes_like(
        self, pet_id: str, query: str, limit: int = 10
    ) -> list[dict]:
        """Fallback LIKE-based search for episodes (used when FTS5 can't handle CJK)."""
        try:
            like_pattern = f"%{query}%"
            cursor = self.conn.execute(
                """SELECT * FROM episodes
                   WHERE pet_id = ? AND summary LIKE ?
                   ORDER BY timestamp DESC
                   LIMIT ?""",
                (pet_id, like_pattern, limit),
            )
            return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.warning(f"LIKE episode search failed: {e}")
            return []

    def _search_facts_like(
        self, pet_id: str, query: str, limit: int = 10
    ) -> list[dict]:
        """Fallback LIKE-based search for facts (used when FTS5 can't handle CJK)."""
        try:
            like_pattern = f"%{query}%"
            cursor = self.conn.execute(
                """SELECT * FROM atomic_facts
                   WHERE pet_id = ? AND fact LIKE ?
                   ORDER BY created_at DESC
                   LIMIT ?""",
                (pet_id, like_pattern, limit),
            )
            return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            logger.warning(f"LIKE fact search failed: {e}")
            return []

    # ==================== User Profile ====================

    def get_user_profile(self, pet_id: str) -> dict:
        """Get the user profile for a pet."""
        cursor = self.conn.execute(
            "SELECT profile_json FROM user_profile WHERE pet_id = ?",
            (pet_id,),
        )
        row = cursor.fetchone()
        if row:
            return json.loads(row["profile_json"])
        return {
            "name": "",
            "routines": [],
            "preferences": [],
            "interests": [],
            "personality_insights": [],
            "last_interaction": 0,
        }

    def update_user_profile(self, pet_id: str, profile: dict, change_reason: str = "update"):
        """
        Update the user profile with version history.

        This saves the previous version to profile_history before updating,
        ensuring full audit trail for accountability.
        """
        now = time.time()

        # Get current version for history
        cursor = self.conn.execute(
            "SELECT profile_json, version FROM user_profile WHERE pet_id = ?",
            (pet_id,),
        )
        row = cursor.fetchone()

        if row:
            old_version = row["version"]
            old_profile = row["profile_json"]
            new_version = old_version + 1

            # Save previous version to history (append-only)
            self.conn.execute(
                """INSERT INTO profile_history (pet_id, profile_json, version, changed_at, change_reason)
                   VALUES (?, ?, ?, ?, ?)""",
                (pet_id, old_profile, old_version, now, change_reason),
            )
        else:
            new_version = 1

        # Update current profile
        self.conn.execute(
            """INSERT OR REPLACE INTO user_profile (pet_id, profile_json, updated_at, version)
               VALUES (?, ?, ?, ?)""",
            (pet_id, json.dumps(profile, ensure_ascii=False), now, new_version),
        )

        # Log the update
        self._log_audit(
            operation="update_user_profile",
            table_name="user_profile",
            record_id=pet_id,
            pet_id=pet_id,
            details=json.dumps({
                "version": new_version,
                "change_reason": change_reason,
                "profile_keys": list(profile.keys()),
            }, ensure_ascii=False),
            performed_by="system",
        )

        self.conn.commit()
        logger.info(f"Updated user profile for {pet_id} to version {new_version}")

    def get_profile_history(self, pet_id: str, limit: int = 10) -> list[dict]:
        """
        Get profile version history for audit purposes.

        Returns previous versions in reverse chronological order.
        """
        cursor = self.conn.execute(
            """SELECT version, changed_at, change_reason, profile_json
               FROM profile_history
               WHERE pet_id = ?
               ORDER BY version DESC
               LIMIT ?""",
            (pet_id, limit),
        )
        rows = []
        for row in cursor.fetchall():
            entry = dict(row)
            entry["profile"] = json.loads(entry.pop("profile_json"))
            rows.append(entry)
        return rows

    def patch_user_profile(self, pet_id: str, patch: dict, change_reason: str = "patch"):
        """
        Apply incremental patch to user profile.
        patch format: { "add": {key: [items]}, "update": {key: value}, "delete": {key: [items]} }

        This calls update_user_profile which handles version history and audit logging.
        """
        profile = self.get_user_profile(pet_id)

        # Add items to lists
        for key, items in patch.get("add", {}).items():
            if key not in profile:
                profile[key] = []
            if isinstance(profile[key], list):
                for item in items:
                    if item not in profile[key]:
                        profile[key].append(item)

        # Update values
        for key, value in patch.get("update", {}).items():
            profile[key] = value

        # Delete items from lists (logged in update_user_profile)
        for key, items in patch.get("delete", {}).items():
            if key in profile and isinstance(profile[key], list):
                profile[key] = [i for i in profile[key] if i not in items]

        self.update_user_profile(pet_id, profile, change_reason=change_reason)

    # ==================== Relationships ====================

    def get_relationship(self, pet_id_1: str, pet_id_2: str) -> dict:
        """Get relationship between two pets."""
        key = tuple(sorted([pet_id_1, pet_id_2]))
        cursor = self.conn.execute(
            "SELECT * FROM relationships WHERE pet_id_1 = ? AND pet_id_2 = ?",
            key,
        )
        row = cursor.fetchone()
        if row:
            result = dict(row)
            result["sentiment_history"] = json.loads(result.get("sentiment_history", "[]"))
            return result
        return {
            "pet_id_1": key[0],
            "pet_id_2": key[1],
            "friendship": 50.0,
            "rivalry": 10.0,
            "total_interactions": 0,
            "last_interaction_at": 0,
            "sentiment_history": [],
        }

    def update_relationship(
        self,
        pet_id_1: str,
        pet_id_2: str,
        friendship_delta: float = 0,
        rivalry_delta: float = 0,
        sentiment_entry: dict = None,
    ):
        """Update relationship between two pets."""
        key = tuple(sorted([pet_id_1, pet_id_2]))
        rel = self.get_relationship(key[0], key[1])

        rel["friendship"] = max(0, min(100, rel["friendship"] + friendship_delta))
        rel["rivalry"] = max(0, min(100, rel["rivalry"] + rivalry_delta))
        rel["total_interactions"] += 1
        rel["last_interaction_at"] = time.time()

        if sentiment_entry:
            history = rel["sentiment_history"]
            if not isinstance(history, list):
                history = []
            history.append(sentiment_entry)
            # Keep last 100 entries
            history = history[-100:]
            rel["sentiment_history"] = history

        self.conn.execute(
            """INSERT OR REPLACE INTO relationships
               (pet_id_1, pet_id_2, friendship, rivalry, total_interactions,
                last_interaction_at, sentiment_history)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                key[0], key[1],
                rel["friendship"], rel["rivalry"],
                rel["total_interactions"], rel["last_interaction_at"],
                json.dumps(rel["sentiment_history"], ensure_ascii=False),
            ),
        )
        self.conn.commit()

    # ==================== Foresight ====================

    def save_foresight(
        self,
        pet_id: str,
        prediction: str,
        confidence: float = 0.5,
        time_range: str = "",
        category: str = "general",
    ) -> str:
        """Save a foresight prediction."""
        foresight_id = str(uuid.uuid4())
        now = time.time()

        self.conn.execute(
            """INSERT INTO foresight (id, pet_id, prediction, confidence, time_range,
               category, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (foresight_id, pet_id, prediction, confidence, time_range, category, now),
        )
        self.conn.commit()
        return foresight_id

    def get_active_foresights(self, pet_id: str, limit: int = 10) -> list[dict]:
        """Get active foresight predictions for a pet."""
        # Only return predictions from the last 7 days
        since = time.time() - 7 * 86400
        cursor = self.conn.execute(
            """SELECT * FROM foresight
               WHERE pet_id = ? AND created_at > ?
               ORDER BY confidence DESC LIMIT ?""",
            (pet_id, since, limit),
        )
        return [dict(row) for row in cursor.fetchall()]

    # ==================== Statistics ====================

    def get_stats(self, pet_id: str) -> dict:
        """Get memory statistics for a pet."""
        stats = {}

        for table in ["episodes", "atomic_facts", "conversations", "foresight"]:
            cursor = self.conn.execute(
                f"SELECT COUNT(*) FROM {table} WHERE pet_id = ?",
                (pet_id,),
            )
            stats[table] = cursor.fetchone()[0]

        return stats

    # ==================== Pet Growth ====================

    def get_pet_growth(self, pet_id: str) -> dict:
        """Return one pet's durable progression profile."""
        cursor = self.conn.execute(
            "SELECT * FROM pet_growth WHERE pet_id = ?",
            (pet_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return {
                "petId": pet_id,
                "xp": 0,
                "level": 1,
                "interactionCount": 0,
                "eventCounts": {},
                "createdAt": None,
                "lastInteractionAt": None,
            }

        return {
            "petId": row["pet_id"],
            "xp": row["xp"],
            "level": level_for_xp(row["xp"]),
            "interactionCount": row["interaction_count"],
            "eventCounts": json.loads(row["event_counts_json"]),
            "createdAt": row["created_at"],
            "lastInteractionAt": row["last_interaction_at"],
        }

    def reward_pet_growth(self, pet_id: str, event: str) -> dict:
        """Persist one rewarded user interaction and return the updated profile."""
        reward = reward_for_event(event)
        profile = self.get_pet_growth(pet_id)
        now = time.time()
        event_counts = profile["eventCounts"]
        event_counts[event] = event_counts.get(event, 0) + 1

        self.conn.execute(
            """INSERT OR REPLACE INTO pet_growth
               (pet_id, xp, interaction_count, event_counts_json, created_at,
                last_interaction_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                pet_id,
                profile["xp"] + reward,
                profile["interactionCount"] + 1,
                json.dumps(event_counts, ensure_ascii=False),
                profile["createdAt"] or now,
                now,
            ),
        )
        self.conn.commit()
        return self.get_pet_growth(pet_id)

    def _rebuild_fts_indexes(self):
        """Rebuild FTS5 indexes to ensure they contain existing data."""
        try:
            self.conn.execute("INSERT INTO episodes_fts(episodes_fts) VALUES('rebuild')")
            self.conn.execute("INSERT INTO facts_fts(facts_fts) VALUES('rebuild')")
            self.conn.commit()
            logger.debug("FTS5 indexes rebuilt")
        except Exception as e:
            logger.warning(f"FTS5 rebuild failed (may not exist yet): {e}")

    def close(self):
        """Close the database connection."""
        self.conn.close()

    def _log_audit(
        self,
        operation: str,
        table_name: str,
        record_id: str,
        pet_id: str,
        details: str,
        performed_by: str = "system",
    ):
        """
        Write an entry to the memory audit log.

        This is called internally by all operations that modify persistent memory.
        Provides full traceability for accountability.
        """
        now = time.time()
        self.conn.execute(
            """INSERT INTO memory_audit_log
               (timestamp, operation, table_name, record_id, pet_id, details, performed_by)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (now, operation, table_name, record_id, pet_id, details, performed_by),
        )
        # Note: commit is handled by the caller

    def get_audit_log(
        self,
        pet_id: str = None,
        operation: str = None,
        limit: int = 100,
    ) -> list[dict]:
        """
        Query the audit log for accountability.

        Args:
            pet_id: Filter by pet (optional)
            operation: Filter by operation type (optional)
            limit: Max entries to return

        Returns:
            List of audit entries in reverse chronological order
        """
        query = "SELECT * FROM memory_audit_log WHERE 1=1"
        params: list = []

        if pet_id:
            query += " AND pet_id = ?"
            params.append(pet_id)
        if operation:
            query += " AND operation = ?"
            params.append(operation)

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        cursor = self.conn.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


# Singleton
_store: Optional[SQLiteStore] = None


def get_store() -> SQLiteStore:
    """Get or create the singleton SQLite store."""
    global _store
    if _store is None:
        _store = SQLiteStore()
    return _store
