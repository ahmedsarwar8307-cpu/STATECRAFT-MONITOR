import unittest

from backend.main import build_event_clusters, event_title_tokens


class EventClusteringRegressionTests(unittest.TestCase):
    def setUp(self):
        self.articles = [
            {
                "id": 101,
                "source": "BBC",
                "title": "Trump to meet Chinese leader Xi Jinping and Russia's Vladimir Putin for joint summit",
                "published": "Mon, 16 Nov 2026 09:00:00 GMT",
                "countries": "China, United States, Russia",
                "topics": "Diplomacy",
            },
            {
                "id": 102,
                "source": "NPR",
                "title": "Trump Putin and Xi plan historic joint meeting in China next week",
                "published": "Tue, 17 Nov 2026 09:00:00 GMT",
                "countries": "China, United States, Russia",
                "topics": "Diplomacy",
            },
            {
                "id": 103,
                "source": "France24",
                "title": "Trump and Xi Jinping prepare for China summit with Putin",
                "published": "Tue, 17 Nov 2026 11:00:00 GMT",
                "countries": "China, United States, Russia",
                "topics": "Diplomacy",
            },
            {
                "id": 104,
                "source": "Euronews",
                "title": "China says no information on whether North Korea's leader Kim will meet Trump",
                "published": "Mon, 16 Nov 2026 12:00:00 GMT",
                "countries": "China, North Korea, United States",
                "topics": "Diplomacy",
            },
        ]

    def test_trump_kim_story_is_not_joined_to_xi_putin_summit(self):
        result = build_event_clusters(
            self.articles,
            window_days=30,
            min_articles=2,
        )

        self.assertEqual(result["cluster_count"], 1)
        summit_cluster = result["clusters"][0]
        self.assertEqual(summit_cluster["article_count"], 3)

        clustered_ids = {
            article["id"] for article in summit_cluster["articles"]
        }
        self.assertEqual(clustered_ids, {101, 102, 103})
        self.assertNotIn(104, clustered_ids)

    def test_related_summit_reports_still_cluster_together(self):
        result = build_event_clusters(
            self.articles[:3],
            window_days=30,
            min_articles=2,
        )

        self.assertEqual(result["cluster_count"], 1)
        self.assertEqual(result["clusters"][0]["article_count"], 3)


    def test_composite_headline_does_not_join_unrelated_events(self):
        articles = self.articles[:3] + [
            {
                "id": 105,
                "source": "NPR",
                "title": "FAA ground stop still affecting thousands of flights. And, Trump meets Xi, Putin in Asia",
                "published": "Mon, 16 Nov 2026 07:08:14 -0500",
                "countries": "United States",
                "topics": "Diplomacy, Transport",
            },
            {
                "id": 106,
                "source": "NPR",
                "title": "Trump heads to Asia to meet with Xi and Putin amid Nvidia fallout",
                "published": "Mon, 16 Nov 2026 05:00:00 -0500",
                "countries": "United States",
                "topics": "Diplomacy, Technology",
            },
        ]

        result = build_event_clusters(
            articles,
            window_days=30,
            min_articles=2,
        )

        summit_cluster = next(
            cluster for cluster in result["clusters"]
            if 101 in {article["id"] for article in cluster["articles"]}
        )
        clustered_ids = {
            article["id"] for article in summit_cluster["articles"]
        }
        self.assertIn(106, clustered_ids)
        self.assertNotIn(105, clustered_ids)

    def test_composite_headline_matching_uses_first_clause(self):
        tokens = event_title_tokens(
            "FAA ground stop still affecting thousands of flights. "
            "And, Trump meets Xi, Putin in Asia"
        )

        self.assertIn("flights", tokens)
        self.assertNotIn("trump", tokens)
        self.assertNotIn("putin", tokens)



if __name__ == "__main__":
    unittest.main()
