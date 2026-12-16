"""Tests for Pulse Weather OS shared data contracts."""

import unittest
from datetime import datetime, timedelta, timezone

from wxcore import DataClass, DataRecord, DataStatus


class DataRecordTests(unittest.TestCase):
    def setUp(self) -> None:
        self.now = datetime.now(timezone.utc)

    def make_record(self, **changes) -> DataRecord:
        values = {
            "source_id": "test-provider",
            "product_id": "sample-product",
            "data_class": DataClass.OBSERVATION,
            "status": DataStatus.FRESH,
            "retrieved_at": self.now,
        }
        values.update(changes)
        return DataRecord(**values)

    def test_rejects_naive_retrieval_timestamp(self) -> None:
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.make_record(retrieved_at=datetime(2026, 1, 1))

    def test_rejects_non_datetime_timestamp(self) -> None:
        with self.assertRaisesRegex(ValueError, "must be a datetime"):
            self.make_record(retrieved_at="2026-10-12T12:00:00Z")

    def test_normalizes_all_timestamps_to_utc(self) -> None:
        offset = timezone(timedelta(hours=-4))
        local_time = datetime(2026, 10, 12, 12, 0, tzinfo=offset)
        record = self.make_record(
            retrieved_at=local_time,
            issued_at=local_time,
            valid_at=local_time,
            expires_at=local_time,
        )
        for field in ("retrieved_at", "issued_at", "valid_at", "expires_at"):
            self.assertEqual(getattr(record, field).utcoffset(), timedelta(0))
        self.assertEqual(record.retrieved_at.hour, 16)

    def test_rejects_invalid_source_class_and_status(self) -> None:
        with self.assertRaisesRegex(ValueError, "data_class"):
            self.make_record(data_class="observation")
        with self.assertRaisesRegex(ValueError, "status"):
            self.make_record(status="fresh")

    def test_rejects_blank_identifiers(self) -> None:
        for field in ("source_id", "product_id"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "non-empty"):
                self.make_record(**{field: "  "})

    def test_geometry_requires_mapping_and_explicit_crs(self) -> None:
        with self.assertRaisesRegex(ValueError, "crs is required"):
            self.make_record(geometry={"type": "Point", "coordinates": [-81, 28]})
        with self.assertRaisesRegex(ValueError, "geometry must be a mapping"):
            self.make_record(geometry="not-geojson", crs="EPSG:4326")

    def test_rejects_non_mapping_attributes(self) -> None:
        with self.assertRaisesRegex(ValueError, "attributes must be a mapping"):
            self.make_record(attributes=["not", "a", "mapping"])

    def test_experimental_records_are_labeled(self) -> None:
        record = self.make_record(data_class=DataClass.EXPERIMENTAL)
        self.assertIn("experimental", record.quality)

    def test_experimental_label_is_not_duplicated_case_insensitively(self) -> None:
        record = self.make_record(
            data_class=DataClass.EXPERIMENTAL,
            quality=("Experimental",),
        )
        self.assertEqual(record.quality, ("Experimental",))

    def test_quality_is_normalized_and_validated(self) -> None:
        record = self.make_record(quality=["good", "checked"])
        self.assertEqual(record.quality, ("good", "checked"))
        with self.assertRaisesRegex(ValueError, "quality entries"):
            self.make_record(quality=("good", "  "))
        with self.assertRaisesRegex(ValueError, "quality must be a sequence"):
            self.make_record(quality="not-a-sequence")

    def test_expiry_is_not_guessed_when_missing(self) -> None:
        self.assertFalse(self.make_record().is_expired)

    def test_expired_record_is_detected(self) -> None:
        record = self.make_record(expires_at=self.now - timedelta(minutes=1))
        self.assertTrue(record.is_expired)

    def test_unavailable_record_is_not_usable(self) -> None:
        record = self.make_record(status=DataStatus.UNAVAILABLE)
        self.assertFalse(record.is_usable)

    def test_serialization_uses_utc_z_suffix(self) -> None:
        result = self.make_record().to_dict()
        self.assertTrue(result["retrieved_at"].endswith("Z"))
        self.assertEqual(result["data_class"], "observation")

    def test_constructor_copies_nested_payload_mappings(self) -> None:
        geometry = {"type": "Point", "coordinates": [-81, 28]}
        attributes = {"details": {"station": "KJAX"}}
        record = self.make_record(
            geometry=geometry,
            crs="EPSG:4326",
            attributes=attributes,
        )
        geometry["coordinates"][0] = 0
        attributes["details"]["station"] = "changed"
        self.assertEqual(record.geometry["coordinates"][0], -81)
        self.assertEqual(record.attributes["details"]["station"], "KJAX")

    def test_serialization_does_not_expose_mutable_nested_data(self) -> None:
        record = self.make_record(
            geometry={"type": "Point", "coordinates": [-81, 28]},
            crs="EPSG:4326",
            attributes={"details": {"station": "KJAX"}},
        )
        result = record.to_dict()
        result["geometry"]["coordinates"][0] = 0
        result["attributes"]["details"]["station"] = "changed"
        self.assertEqual(record.geometry["coordinates"][0], -81)
        self.assertEqual(record.attributes["details"]["station"], "KJAX")


if __name__ == "__main__":
    unittest.main()
