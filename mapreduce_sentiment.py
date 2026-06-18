from mrjob.job import MRJob
from mrjob.step import MRStep
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

class SentimentMR(MRJob):
    def steps(self):
        return [MRStep(mapper=self.mapper, reducer=self.reducer)]

    def mapper(self, _, line):
        try:
            # Sentiment140 format: polarity,id,date,query,user,text
            # Split on comma but text may contain commas — take last field
            parts = line.strip().split(',')
            if len(parts) >= 6:
                text = ','.join(parts[5:]).strip().strip('"')
            else:
                return
            if not text or text == 'text':
                return
            analyzer = SentimentIntensityAnalyzer()
            score = analyzer.polarity_scores(text)['compound']
            if score >= 0.05:
                yield 'positive', 1
            elif score <= -0.05:
                yield 'negative', 1
            else:
                yield 'neutral', 1
        except:
            pass

    def reducer(self, key, values):
        yield key, sum(values)

if __name__ == '__main__':
    SentimentMR.run()
