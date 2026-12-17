from mrjob.job import MRJob


class MapReduceDistinct(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        published = data[2].strip().split()[0]  # "M/D/YYYY"
        year = published.split('/')[2]  # Get the year
        if year == '2018':  # Check the year
            yield published, None  # Keep the date (Get the date)

    def reducer(self, key, values):
        yield key, None  # Show the result grouped by key


if __name__ == '__main__':
    MapReduceDistinct.run()
