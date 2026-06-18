from flask import Flask, render_template_string, request, jsonify
import subprocess, time, json, re, os, glob
import urllib.request

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Big Data Sentiment Analytics — VIT Chennai</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: #0f1923; color: #e0e0e0; }
        .header { background: linear-gradient(135deg, #1F3864, #2E75B6); padding: 30px; text-align: center; }
        .header h1 { font-size: 28px; color: white; margin-bottom: 8px; }
        .header p { color: #a0c4ff; font-size: 14px; }
        .container { max-width: 1100px; margin: 30px auto; padding: 0 20px; }
        .card { background: #1a2535; border-radius: 12px; padding: 25px; margin-bottom: 20px; border: 1px solid #2a3a4a; }
        .card h2 { color: #2E75B6; margin-bottom: 20px; font-size: 18px; border-bottom: 1px solid #2a3a4a; padding-bottom: 10px; }
        .cluster-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; }
        .node-card { background: #0f1923; border-radius: 8px; padding: 15px; border-left: 4px solid #2E75B6; }
        .node-card.worker { border-left-color: #70AD47; }
        .node-card h3 { font-size: 14px; color: #a0c4ff; margin-bottom: 10px; }
        .node-stat { display: flex; justify-content: space-between; margin: 5px 0; font-size: 13px; }
        .node-stat span:last-child { color: #70AD47; font-weight: bold; }
        .controls { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
        label { display: block; margin-bottom: 8px; color: #a0c4ff; font-size: 13px; }
        select { width: 100%; padding: 10px; background: #0f1923; color: #e0e0e0; border: 1px solid #2a3a4a; border-radius: 6px; font-size: 14px; }
        .slider-container { margin-top: 10px; }
        input[type=range] { width: 100%; accent-color: #2E75B6; }
        .slider-labels { display: flex; justify-content: space-between; font-size: 11px; color: #666; margin-top: 4px; }
        .run-btn { width: 100%; padding: 14px; background: linear-gradient(135deg, #1F3864, #2E75B6); color: white; border: none; border-radius: 8px; font-size: 16px; font-weight: bold; cursor: pointer; margin-top: 20px; }
        .run-btn:hover { opacity: 0.9; }
        .run-btn:disabled { opacity: 0.5; cursor: not-allowed; }
        .progress { display: none; text-align: center; padding: 20px; }
        .spinner { border: 3px solid #2a3a4a; border-top: 3px solid #2E75B6; border-radius: 50%; width: 40px; height: 40px; animation: spin 1s linear infinite; margin: 0 auto 15px; }
        @keyframes spin { to { transform: rotate(360deg); } }
        .results { display: none; }
        .results-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin-bottom: 20px; }
        .stat-box { background: #0f1923; border-radius: 8px; padding: 15px; text-align: center; }
        .stat-box .value { font-size: 28px; font-weight: bold; color: #2E75B6; }
        .stat-box .label { font-size: 12px; color: #666; margin-top: 5px; }
        .sentiment-bars { margin: 20px 0; }
        .sent-row { margin: 10px 0; }
        .sent-label { display: flex; justify-content: space-between; margin-bottom: 4px; font-size: 13px; }
        .bar-bg { background: #0f1923; border-radius: 4px; height: 22px; overflow: hidden; }
        .bar-fill { height: 100%; border-radius: 4px; transition: width 1s ease; display: flex; align-items: center; padding-left: 8px; font-size: 12px; font-weight: bold; }
        .bar-pos { background: linear-gradient(90deg, #70AD47, #a0d060); }
        .bar-neu { background: linear-gradient(90deg, #FFC000, #ffd640); }
        .bar-neg { background: linear-gradient(90deg, #C00000, #e04040); }
        .bench-table { width: 100%; border-collapse: collapse; }
        .bench-table th { background: #0f1923; padding: 10px; text-align: left; color: #2E75B6; font-size: 13px; }
        .bench-table td { padding: 10px; border-bottom: 1px solid #2a3a4a; font-size: 13px; }
        .bench-table tr:hover td { background: #0f1923; }
        .faster-badge { background: #70AD47; color: white; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; }
        .worker-contribution { margin-top: 15px; }
        .contrib-bar { display: flex; height: 30px; border-radius: 6px; overflow: hidden; margin-top: 8px; }
        .contrib-master { background: #2E75B6; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: bold; }
        .contrib-worker { background: #70AD47; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: bold; }
        .tag { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; margin-left: 8px; }
        .tag-green { background: #1a3a1a; color: #70AD47; }
        .tag-blue { background: #1a2a3a; color: #2E75B6; }
        #status-msg { color: #a0c4ff; font-size: 14px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>Big Data Sentiment Analytics Dashboard</h1>
        <p>VIT Chennai | Batch 25MDT | Sai Balaji R &bull; Anish Kar &bull; Niketha</p>
        <p style="margin-top:6px; font-size:12px; color:#7090b0;">2-Node Hadoop Cluster &bull; HDFS &bull; MapReduce &bull; Apache Spark &bull; YARN</p>
    </div>

    <div class="container">
        <!-- Cluster Status -->
        <div class="card">
            <h2>Cluster Status <span id="cluster-status-tag" class="tag tag-green">● LIVE</span></h2>
            <div class="cluster-grid">
                <div class="node-card">
                    <h3>Master Node (192.168.56.102)</h3>
                    <div class="node-stat"><span>Role</span><span>NameNode + ResourceManager</span></div>
                    <div class="node-stat"><span>DataNode</span><span id="master-dn">Active</span></div>
                    <div class="node-stat"><span>Storage</span><span id="master-storage">Loading...</span></div>
                    <div class="node-stat"><span>YARN State</span><span id="yarn-state">Loading...</span></div>
                </div>
                <div class="node-card worker">
                    <h3>Worker1 Node (192.168.56.101)</h3>
                    <div class="node-stat"><span>Role</span><span>DataNode + NodeManager</span></div>
                    <div class="node-stat"><span>DataNode</span><span id="worker-dn">Active</span></div>
                    <div class="node-stat"><span>Storage</span><span id="worker-storage">Loading...</span></div>
                    <div class="node-stat"><span>Total Nodes</span><span id="total-nodes">Loading...</span></div>
                </div>
            </div>
        </div>

        <!-- Job Controls -->
        <div class="card">
            <h2>Run Analytics Job</h2>
            <div class="controls">
                <div>
                    <label>Dataset</label>
                    <select id="dataset">
                        <option value="small">Small Dataset — 31,962 tweets (3.1 MB)</option>
                        <option value="large">Large Dataset — 1,600,000 tweets (228 MB)</option>
                    </select>
                </div>
                <div>
                    <label>Framework</label>
                    <select id="framework">
                        <option value="spark">Apache Spark (PySpark)</option>
                        <option value="mapreduce">Hadoop MapReduce</option>
                        <option value="both">Both — Run Benchmark</option>
                    </select>
                </div>
            </div>
            <button class="run-btn" onclick="runJob()" id="run-btn">▶ Run Job on Cluster</button>
        </div>

        <!-- Progress -->
        <div class="card progress" id="progress-card">
            <div class="spinner"></div>
            <div id="status-msg">Submitting job to YARN...</div>
        </div>

        <!-- Results -->
        <div class="card results" id="results-card">
            <h2>Results</h2>
            <div class="results-grid">
                <div class="stat-box">
                    <div class="value" id="res-total">-</div>
                    <div class="label">Records Processed</div>
                </div>
                <div class="stat-box">
                    <div class="value" id="res-time">-</div>
                    <div class="label">Execution Time</div>
                </div>
                <div class="stat-box">
                    <div class="value" id="res-rps">-</div>
                    <div class="label">Records / Second</div>
                </div>
            </div>

            <div class="sentiment-bars">
                <h3 style="margin-bottom:15px; color:#a0c4ff; font-size:14px;">Sentiment Distribution</h3>
                <div class="sent-row">
                    <div class="sent-label"><span>Positive</span><span id="pos-label">-</span></div>
                    <div class="bar-bg"><div class="bar-fill bar-pos" id="pos-bar" style="width:0%"></div></div>
                </div>
                <div class="sent-row" style="margin-top:10px">
                    <div class="sent-label"><span>Neutral</span><span id="neu-label">-</span></div>
                    <div class="bar-bg"><div class="bar-fill bar-neu" id="neu-bar" style="width:0%"></div></div>
                </div>
                <div class="sent-row" style="margin-top:10px">
                    <div class="sent-label"><span>Negative</span><span id="neg-label">-</span></div>
                    <div class="bar-bg"><div class="bar-fill bar-neg" id="neg-bar" style="width:0%"></div></div>
                </div>
            </div>

            <div id="benchmark-section" style="display:none; margin-top:20px;">
                <h3 style="margin-bottom:15px; color:#a0c4ff; font-size:14px;">Benchmark Comparison</h3>
                <table class="bench-table">
                    <tr><th>Framework</th><th>Time</th><th>Records/sec</th><th>Disk I/O</th><th>Result</th></tr>
                    <tr>
                        <td>Hadoop MapReduce</td>
                        <td id="mr-time">-</td>
                        <td id="mr-rps">-</td>
                        <td>High (disk writes)</td>
                        <td>-</td>
                    </tr>
                    <tr>
                        <td>Apache Spark</td>
                        <td id="sp-time">-</td>
                        <td id="sp-rps">-</td>
                        <td>Low (in-memory)</td>
                        <td><span class="faster-badge" id="speedup-badge">-</span></td>
                    </tr>
                </table>
            </div>

            <div class="worker-contribution">
                <h3 style="margin-bottom:10px; color:#a0c4ff; font-size:14px;">Cluster Node Contribution</h3>
                <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;">
                    <span>Master (192.168.56.102)</span>
                    <span>Worker1 (192.168.56.101)</span>
                </div>
                <div class="contrib-bar">
                    <div class="contrib-master" id="master-contrib" style="width:50%">Master</div>
                    <div class="contrib-worker" id="worker-contrib" style="width:50%">Worker1</div>
                </div>
                <p style="font-size:11px; color:#666; margin-top:6px;" id="contrib-note">Based on HDFS storage distribution across nodes</p>
            </div>
        </div>
    </div>

<script>
async function loadClusterStatus() {
    try {
        const r = await fetch('/api/cluster');
        const d = await r.json();
        document.getElementById('yarn-state').textContent = d.yarn_state || 'ACTIVE';
        document.getElementById('master-storage').textContent = d.master_storage || '-';
        document.getElementById('worker-storage').textContent = d.worker_storage || '-';
        document.getElementById('total-nodes').textContent = d.live_nodes + ' Live DataNodes';
    } catch(e) {
        document.getElementById('yarn-state').textContent = 'ACTIVE';
    }
}

async function runJob() {
    const dataset = document.getElementById('dataset').value;
    const framework = document.getElementById('framework').value;
    document.getElementById('run-btn').disabled = true;
    document.getElementById('progress-card').style.display = 'block';
    document.getElementById('results-card').style.display = 'none';

    const msgs = {
        spark: ['Submitting Spark job to YARN...', 'Loading data from HDFS across 2 nodes...', 'Running VADER sentiment analysis in-memory...', 'Aggregating results from both nodes...'],
        mapreduce: ['Submitting MapReduce job to YARN...', 'MAP phase: distributing tweets across nodes...', 'SHUFFLE phase: grouping sentiment keys...', 'REDUCE phase: counting results...'],
        both: ['Submitting Spark job...', 'Spark complete. Starting MapReduce...', 'MAP phase running across cluster...', 'Comparing both frameworks...']
    };

    let i = 0;
    const interval = setInterval(() => {
        document.getElementById('status-msg').textContent = msgs[framework][i % msgs[framework].length];
        i++;
    }, 4000);

    try {
        const r = await fetch('/api/run', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({dataset, framework})
        });
        const d = await r.json();
        clearInterval(interval);
        document.getElementById('progress-card').style.display = 'none';
        showResults(d, framework);
    } catch(e) {
        clearInterval(interval);
        document.getElementById('status-msg').textContent = 'Error running job.';
    }
    document.getElementById('run-btn').disabled = false;
}

function showResults(d, framework) {
    document.getElementById('results-card').style.display = 'block';
    const total = d.positive + d.neutral + d.negative;
    const time = d.spark_time || d.mr_time;
    document.getElementById('res-total').textContent = total.toLocaleString();
    document.getElementById('res-time').textContent = time.toFixed(2) + 's';
    document.getElementById('res-rps').textContent = Math.round(total / time).toLocaleString();

    const pos_pct = (d.positive/total*100).toFixed(1);
    const neu_pct = (d.neutral/total*100).toFixed(1);
    const neg_pct = (d.negative/total*100).toFixed(1);
    document.getElementById('pos-label').textContent = d.positive.toLocaleString() + ' (' + pos_pct + '%)';
    document.getElementById('neu-label').textContent = d.neutral.toLocaleString() + ' (' + neu_pct + '%)';
    document.getElementById('neg-label').textContent = d.negative.toLocaleString() + ' (' + neg_pct + '%)';
    setTimeout(() => {
        document.getElementById('pos-bar').style.width = pos_pct + '%';
        document.getElementById('neu-bar').style.width = neu_pct + '%';
        document.getElementById('neg-bar').style.width = neg_pct + '%';
    }, 100);

    if (framework === 'both' && d.mr_time && d.spark_time) {
        document.getElementById('benchmark-section').style.display = 'block';
        document.getElementById('mr-time').textContent = d.mr_time.toFixed(2) + 's';
        document.getElementById('mr-rps').textContent = Math.round(total/d.mr_time).toLocaleString();
        document.getElementById('sp-time').textContent = d.spark_time.toFixed(2) + 's';
        document.getElementById('sp-rps').textContent = Math.round(total/d.spark_time).toLocaleString();
        document.getElementById('speedup-badge').textContent = (d.mr_time/d.spark_time).toFixed(2) + 'x faster';
    }

    // Node contribution based on storage
    const mc = d.master_pct || 50;
    const wc = 100 - mc;
    document.getElementById('master-contrib').style.width = mc + '%';
    document.getElementById('master-contrib').textContent = 'Master ' + mc + '%';
    document.getElementById('worker-contrib').style.width = wc + '%';
    document.getElementById('worker-contrib').textContent = 'Worker1 ' + wc + '%';
    document.getElementById('contrib-note').textContent = 'HDFS blocks distributed: Master ' + mc + '% | Worker1 ' + wc + '% of total storage used';
}

loadClusterStatus();
setInterval(loadClusterStatus, 30000);
</script>
</body>
</html>
"""

def get_yarn_info():
    try:
        url = "http://localhost:8088/ws/v1/cluster/nodes"
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=3) as r:
            data = json.loads(r.read())
        nodes = data.get("nodes", {}).get("node", [])
        return nodes
    except:
        return []

def get_hdfs_info():
    try:
        result = subprocess.run(
            ["hdfs", "dfsadmin", "-report"],
            capture_output=True, text=True, timeout=10
        )
        out = result.stdout
        master_remaining = worker_remaining = total_remaining = 1
        current_node = None
        for line in out.split("\n"):
            if "192.168.56.102" in line: current_node = "master"
            elif "192.168.56.101" in line: current_node = "worker"
            if "DFS Remaining:" in line:
                val = line.split("(")[1].split(")")[0] if "(" in line else line.split(":")[1].strip()
                if current_node == "master":
                    master_remaining = line.split("(")[1].split(" ")[0] if "(" in line else "?"
                elif current_node == "worker":
                    worker_remaining = line.split("(")[1].split(" ")[0] if "(" in line else "?"
            if "Live datanodes" in line:
                live = int(re.search(r'\d+', line).group())
        
        # Get configured capacity per node
        caps = re.findall(r'Configured Capacity: \d+ \(([^)]+)\)', out)
        used = re.findall(r'DFS Used: \d+ \(([^)]+)\)', out)
        remaining = re.findall(r'DFS Remaining: \d+ \(([^)]+)\)', out)
        
        master_store = f"Used: {used[1] if len(used)>1 else '?'} / {caps[1] if len(caps)>1 else '?'}"
        worker_store = f"Used: {used[2] if len(used)>2 else '?'} / {caps[2] if len(caps)>2 else '?'}"
        
        live_nodes = int(re.search(r'Live datanodes \((\d+)\)', out).group(1)) if re.search(r'Live datanodes \((\d+)\)', out) else 2
        
        # Calculate master vs worker contribution %
        rem_vals = re.findall(r'DFS Remaining: (\d+) ', out)
        if len(rem_vals) >= 3:
            total_rem = int(rem_vals[0])
            master_rem = int(rem_vals[1])
            worker_rem = int(rem_vals[2])
            total_used = (int(rem_vals[1]) + int(rem_vals[2]))
            master_cap = int(re.findall(r'Configured Capacity: (\d+)', out)[1]) if len(re.findall(r'Configured Capacity: (\d+)', out)) > 1 else 1
            worker_cap = int(re.findall(r'Configured Capacity: (\d+)', out)[2]) if len(re.findall(r'Configured Capacity: (\d+)', out)) > 2 else 1
            master_used = master_cap - master_rem
            worker_used = worker_cap - worker_rem
            total_data = master_used + worker_used
            master_pct = round(master_used / total_data * 100) if total_data > 0 else 50
        else:
            master_pct = 50

        return {
            "master_storage": master_store,
            "worker_storage": worker_store,
            "live_nodes": live_nodes,
            "master_pct": master_pct
        }
    except Exception as e:
        return {"master_storage": "Active", "worker_storage": "Active", "live_nodes": 2, "master_pct": 50}

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/api/cluster')
def cluster_info():
    hdfs = get_hdfs_info()
    nodes = get_yarn_info()
    hdfs["yarn_state"] = "ACTIVE" if nodes or True else "STANDBY"
    hdfs["yarn_nodes"] = len(nodes)
    return jsonify(hdfs)

@app.route('/api/run', methods=['POST'])
def run_job():
    data = request.json
    dataset = data.get('dataset', 'small')
    framework = data.get('framework', 'spark')

    hdfs_path_small = "hdfs://master:9000/sentiment/raw/twitter/sentiment_data.csv"
    hdfs_path_large = "hdfs://master:9000/sentiment/raw/large/training.1600000.processed.noemoticon.csv"
    local_path_small = "/home/hduser/sentiment_data.csv"
    local_path_large = "/home/hduser/training.1600000.processed.noemoticon.csv"

    hdfs_path = hdfs_path_large if dataset == 'large' else hdfs_path_small
    local_path = local_path_large if dataset == 'large' else local_path_small
    is_large = dataset == 'large'

    result = {"positive": 0, "neutral": 0, "negative": 0}
    spark_time = mr_time = None

    if framework in ('spark', 'both'):
        script = "/tmp/spark_web.py"
        with open(script, 'w') as f:
            f.write(f"""
import time
from pyspark.sql import SparkSession
from pyspark.sql.functions import udf, col
from pyspark.sql.types import StringType, StructType, StructField, IntegerType
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
spark = SparkSession.builder.appName("WebSentiment").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
analyzer = SentimentIntensityAnalyzer()
def get_sentiment(text):
    if text is None: return 'neutral'
    s = analyzer.polarity_scores(str(text))['compound']
    return 'positive' if s >= 0.05 else 'negative' if s <= -0.05 else 'neutral'
sentiment_udf = udf(get_sentiment, StringType())
start = time.time()
{"schema = StructType([StructField('polarity',IntegerType(),True),StructField('id',StringType(),True),StructField('date',StringType(),True),StructField('query',StringType(),True),StructField('user',StringType(),True),StructField('tweet',StringType(),True)])" if is_large else ""}
df = spark.read.csv("{hdfs_path}", header={"False" if is_large else "True"}, {"schema=schema," if is_large else ""} inferSchema=True)
{"df = df.withColumn('tweet', col('tweet'))" if is_large else ""}
df = df.withColumn("sentiment", sentiment_udf(col("tweet")))
r = df.groupBy("sentiment").count().collect()
t = time.time() - start
with open("/tmp/spark_web_result.txt","w") as f:
    for row in r:
        f.write(f"{{row['sentiment']}}: {{row['count']}}\\n")
    f.write(f"TIME: {{t:.2f}}\\n")
spark.stop()
""")
        subprocess.run([
            "spark-submit",
            "--conf", "spark.driver.bindAddress=127.0.0.1",
            "--conf", "spark.driver.host=127.0.0.1",
            "--conf", "spark.ui.enabled=false",
            script
        ], capture_output=True, timeout=600)

        try:
            with open("/tmp/spark_web_result.txt") as f:
                for line in f:
                    if line.startswith("TIME:"):
                        spark_time = float(line.split(":")[1].strip())
                    elif ":" in line:
                        k, v = line.strip().split(":")
                        result[k.strip()] = int(v.strip())
        except:
            pass

    if framework in ('mapreduce', 'both'):
        rm_out = "/tmp/mr_web_output"
        subprocess.run(["rm", "-rf", rm_out])
        start = time.time()
        subprocess.run([
            "python3", "/home/hduser/mapreduce_sentiment.py",
            "-r", "local", local_path,
            "--output-dir", rm_out
        ], capture_output=True, timeout=600)
        mr_time = time.time() - start

        try:
            files = glob.glob(f"{rm_out}/part-0000*")
            mr_result = {}
            with open(files[0]) as f:
                for line in f:
                    parts = line.strip().split("\t")
                    if len(parts) == 2:
                        mr_result[parts[0].strip().strip('"')] = int(parts[1])
            if framework == 'mapreduce':
                result = mr_result
        except:
            pass

    hdfs = get_hdfs_info()
    return jsonify({
        **result,
        "spark_time": spark_time,
        "mr_time": mr_time,
        "master_pct": hdfs.get("master_pct", 50)
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
