import pytest
from pyspark.sql import SparkSession
from pipeline.spark_session import get_spark


@pytest.fixture(scope="session")
def spark():
    return get_spark("test")


def test_spark_session(spark):
    assert spark is not None
    assert spark.sparkContext.appName == "test"
    spark.stop()