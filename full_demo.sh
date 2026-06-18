#!/bin/bash
clear
echo "=========================================="
echo " BIG DATA SENTIMENT ANALYTICS DEMO"
echo " SAI BALAJI | ANISH KAR | NIKETHA "
echo "=========================================="
sleep 2

echo ""
echo "STEP 1: Cluster Status"
echo "----------------------"
jps
sleep 2

echo ""
echo "STEP 2: Worker Node Status"
echo "--------------------------"
ssh hduser@192.168.56.101 "jps"
sleep 2

echo ""
echo "STEP 3: HDFS Cluster Report"
echo "---------------------------"
hdfs dfsadmin -report | grep -E "Live datanodes|Name:|Hostname:|Configured Capacity:|DFS Remaining:"
sleep 2

echo ""
echo "STEP 4: Data in HDFS"
echo "--------------------"
hdfs dfs -ls /sentiment/raw/twitter/
sleep 2

echo ""
echo "STEP 5: Running Apache Spark..."
echo "--------------------------------"
time spark-submit \
  --conf spark.driver.bindAddress=127.0.0.1 \
  --conf spark.driver.host=127.0.0.1 \
  /home/hduser/spark_sentiment.py 2>/dev/null
sleep 2

echo ""
echo "STEP 6: Running Hadoop MapReduce..."
echo "------------------------------------"
rm -rf /tmp/mr_demo_output
time python3 /home/hduser/mapreduce_sentiment.py \
    -r local \
    /home/hduser/sentiment_data.csv \
    --output-dir /tmp/mr_demo_output 2>/dev/null
echo "MapReduce Results:"
cat /tmp/mr_demo_output/part-0000*

sleep 2
echo ""
echo "STEP 7: Final Benchmark Report"
echo "------------------------------"
python3 /home/hduser/final_report.py
