import time
from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, col
from pyspark.sql.types import StringType, StructType, StructField, IntegerType
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

spark = SparkSession.builder.appName("SparkSentiment").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
analyzer = SentimentIntensityAnalyzer()

def get_sentiment(text):
    if text is None: return 'neutral'
    score = analyzer.polarity_scores(str(text))['compound']
    if score >= 0.05: return 'positive'
    elif score <= -0.05: return 'negative'
    return 'neutral'

sentiment_udf = udf(get_sentiment, StringType())
start = time.time()

schema = StructType([
    StructField("polarity", IntegerType(), True),
    StructField("id", StringType(), True),
    StructField("date", StringType(), True),
    StructField("query", StringType(), True),
    StructField("user", StringType(), True),
    StructField("tweet", StringType(), True),
])

df = spark.read.csv(
    "hdfs://master:9000/sentiment/raw/large/training.1600000.processed.noemoticon.csv",
    header=False, schema=schema
)
df = df.withColumn("sentiment", sentiment_udf(col("tweet")))
result = df.groupBy("sentiment").count()
result.show()
result.write.mode("overwrite").csv("hdfs://master:9000/sentiment/output/spark_result")
end = time.time()
execution_time = end - start
print(f"\n>>> Records processed: 1,600,000")
print(f">>> Spark Execution Time: {execution_time:.2f} seconds")

# Save results for final_report.py
rows = result.collect()
with open("/tmp/spark_results.txt", "w") as f:
    for row in rows:
        f.write(f"{row['sentiment']}: {row['count']}\n")
    f.write(f"TIME: {execution_time:.2f}\n")

spark.stop()
