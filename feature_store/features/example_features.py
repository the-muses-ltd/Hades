"""Example Feast feature definitions for demonstration."""

from datetime import timedelta

from feast import Entity, FeatureView, Field, FileSource
from feast.types import Float32, Int64, String

# Entity definitions
customer = Entity(
    name="customer_id",
    join_keys=["customer_id"],
    description="Unique customer identifier",
)

# Data source
customer_stats_source = FileSource(
    path="feature_store/data/customer_stats.parquet",
    timestamp_field="event_timestamp",
)

# Feature view
customer_stats_fv = FeatureView(
    name="customer_stats",
    entities=[customer],
    ttl=timedelta(days=90),
    schema=[
        Field(name="total_orders", dtype=Int64),
        Field(name="avg_order_value", dtype=Float32),
        Field(name="days_since_last_order", dtype=Int64),
        Field(name="customer_segment", dtype=String),
    ],
    source=customer_stats_source,
    online=True,
    description="Customer purchase statistics",
)
