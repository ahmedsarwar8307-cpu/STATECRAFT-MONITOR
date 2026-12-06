import os
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

from backend.main import CLASSIFICATION_PIPELINE_VERSION, scheduled_news_refresh
from src import news_collector


class ScheduledNewsRefreshTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "test.db")
        connection = sqlite3.connect(self.database_path)
        connection.execute("""
            CREATE TABLE articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                title TEXT NOT NULL,
                published TEXT,
                link TEXT UNIQUE NOT NULL,
                countries TEXT,
                topics TEXT
            )
        """)
        connection.commit()
        connection.close()

    def tearDown(self):
        self.temp_dir.cleanup()

    def open_database(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def test_refresh_upserts_classified_articles_and_records_history(self):
        title = "France and Malaysia agree rare earths deal"
        link = "https://example.com/story"

        def fake_collect(source_name, rss_url, **kwargs):
            article = {
                "source": source_name,
                "title": title,
                "published": "2026-12-06T08:00:00+00:00",
                "link": link,
            }
            result = {
                "source": source_name,
                "status": "ok",
                "attempts": 1,
                "accepted_articles": 1,
                "error": None,
                "attempt_errors": [],
            }
            return [article], result

        with (
            patch.dict(os.environ, {"CRON_SECRET": "test-secret"}),
            patch.dict(news_collector.NEWS_SOURCES, {"Test A": "https://feed-a", "Test B": "https://feed-b"}, clear=True),
            patch.object(news_collector, "collect_source", side_effect=fake_collect),
            patch("backend.main.get_database_connection", side_effect=self.open_database),
        ):
            result = scheduled_news_refresh(
                SimpleNamespace(headers={"authorization": "Bearer test-secret"})
            )

        self.assertTrue(result["success"])
        self.assertEqual(result["articles_upserted"], 1)
        self.assertEqual(result["collection"]["duplicates_removed"], 1)
        self.assertEqual(result["collection"]["articles_reclassified"], 1)
        self.assertTrue(result["collection"]["dataset_updated"])

        connection = self.open_database()
        try:
            articles = connection.execute(
                "SELECT source, countries, topics FROM articles"
            ).fetchall()
            history = connection.execute(
                "SELECT record_json FROM collection_history"
            ).fetchall()
        finally:
            connection.close()

        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]["source"], "Test A")
        self.assertEqual(articles[0]["countries"], "France, Malaysia")
        self.assertIn("Diplomacy", articles[0]["topics"])
        self.assertIn("Trade", articles[0]["topics"])
        self.assertEqual(len(history), 1)

    def test_refresh_rejects_requests_without_the_cron_secret(self):
        with (
            patch.dict(os.environ, {"CRON_SECRET": "test-secret"}),
            patch("backend.main.get_database_connection") as database,
        ):
            with self.assertRaises(HTTPException) as raised:
                scheduled_news_refresh(
                    SimpleNamespace(headers={"authorization": "Bearer wrong"})
                )

        self.assertEqual(raised.exception.status_code, 401)
        database.assert_not_called()


    def test_current_classification_version_skips_full_reprocessing(self):
        connection = sqlite3.connect(self.database_path)
        connection.execute("""
            CREATE TABLE pipeline_metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        connection.execute(
            "INSERT INTO pipeline_metadata (key, value) VALUES (?, ?)",
            ("classification_pipeline_version", CLASSIFICATION_PIPELINE_VERSION),
        )
        connection.commit()
        connection.close()

        def fake_collect(source_name, rss_url, **kwargs):
            return [], {
                "source": source_name,
                "status": "ok",
                "attempts": 1,
                "accepted_articles": 0,
                "error": None,
                "attempt_errors": [],
            }

        with (
            patch.dict(os.environ, {"CRON_SECRET": "test-secret"}),
            patch.dict(news_collector.NEWS_SOURCES, {"Test A": "https://feed-a"}, clear=True),
            patch.object(news_collector, "collect_source", side_effect=fake_collect),
            patch("backend.main.get_database_connection", side_effect=self.open_database),
        ):
            result = scheduled_news_refresh(
                SimpleNamespace(headers={"authorization": "Bearer test-secret"})
            )

        self.assertEqual(result["collection"]["articles_reclassified"], 0)
        self.assertFalse(result["collection"]["dataset_updated"])




if __name__ == "__main__":
    unittest.main()
