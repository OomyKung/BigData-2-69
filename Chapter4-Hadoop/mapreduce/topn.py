from mrjob.job import MRJob
from mrjob.step import MRStep

N = 3  # Define N


class MapReduceTopN(MRJob):
    def mapper(self, _, line):
        data = line.split(',')
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()
        year = data[2].strip().split()[0].split('/')[2]  # Get the year from "M/D/YYYY H:MM"
        yield (year, status_type), 1  # (year, status type) as key, 1 as value

    def reducer_count(self, key, values):
        yield key[0], (sum(values), key[1])  # Count the number of status type of each year

    def reducer_topN(self, key, values):
        sorted_values = sorted(values, reverse=True)  # Sort values (largest count first)
        yield key, sorted_values[:N]  # Get topN

    def steps(self):
        return [MRStep(mapper=self.mapper, reducer=self.reducer_count),
                MRStep(reducer=self.reducer_topN)]


if __name__ == '__main__':
    MapReduceTopN.run()
