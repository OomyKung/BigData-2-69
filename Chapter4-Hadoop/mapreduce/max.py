from mrjob.job import MRJob
from mrjob.step import MRStep


class MapReduceMax(MRJob):
    def mapper(self, _, line):
        data = line.split(',')
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()
        year = data[2].strip().split()[0].split('/')[2]  # Get the year from "M/D/YYYY H:MM"
        yield (year, status_type), 1  # (year, status type) as key, 1 as value

    def reducer_count(self, key, values):
        yield key[0], (sum(values), key[1])  # Count the number of status type of each year

    def reducer_max(self, key, values):
        yield key, max(values)  # Find the maximum number of status type of each year

    def steps(self):
        return [MRStep(mapper=self.mapper, reducer=self.reducer_count),
                MRStep(reducer=self.reducer_max)]


if __name__ == '__main__':
    MapReduceMax.run()
