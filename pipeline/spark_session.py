from pyspark.sql import SparkSession

def get_spark(app_name="fintech-payments"):
    return (
        SparkSession.builder
        .appName(app_name)
        .master("local[*]")
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.executor.memory", "4g")
        .config("spark.driver.memory", "4g")
        .config("spark.driver.extraJavaOptions", "-Dhadoop.home.dir=C:/Users/kcdar/hadoop")
        .getOrCreate()
)
