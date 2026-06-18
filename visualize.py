import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from datetime import datetime

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
outfile = f"/home/hduser/project_results_{timestamp}.png"

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.patch.set_facecolor('white')
fig.suptitle('Cross-Platform Sentiment Analytics — VIT Chennai Big Data Project',
             fontsize=13, fontweight='bold', color='#1F3864', y=1.02)

labels = ['Positive\n49.3%', 'Neutral\n31.7%', 'Negative\n19.0%']
sizes = [15758, 10137, 6067]
colors = ['#70AD47', '#FFC000', '#C00000']
axes[0].pie(sizes, explode=(0.05,0,0), labels=labels, colors=colors,
            autopct='', shadow=True, startangle=90,
            textprops={'fontsize': 11, 'fontweight': 'bold'})
axes[0].set_title('Sentiment Distribution\n(31,962 Tweets)',
                  fontweight='bold', color='#1F3864')

frameworks = ['Hadoop\nMapReduce', 'Apache\nSpark']
times = [42, 11]
bar_colors = ['#2E75B6', '#70AD47']
bars = axes[1].bar(frameworks, times, color=bar_colors, width=0.45,
                   edgecolor='white', linewidth=2)
axes[1].set_ylabel('Execution Time (seconds)', fontsize=11)
axes[1].set_title('Performance Benchmark\n(2-Node Hadoop Cluster)',
                  fontweight='bold', color='#1F3864')
axes[1].set_ylim(0, 55)
axes[1].set_facecolor('#F8F9FA')
for bar, t, tp in zip(bars, times, [761, 2853]):
    axes[1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 1,
                f'{t}s\n({tp} rec/s)', ha='center', va='bottom',
                fontsize=10, fontweight='bold')
axes[1].annotate('Spark is\n3.75x faster!', xy=(1, 11), xytext=(0.3, 35),
                fontsize=10, color='#70AD47', fontweight='bold',
                arrowprops=dict(arrowstyle='->', color='#70AD47', lw=2))

plt.tight_layout()
plt.savefig(outfile, dpi=150, bbox_inches='tight', facecolor='white')
print(f"Chart saved: {outfile}")
