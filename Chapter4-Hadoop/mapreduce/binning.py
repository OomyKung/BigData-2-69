from mrjob.job import MRJob


class MapReduceBinning(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()  # Get the status type
        year = data[2].strip().split()[0].split('/')[2]  # Get the year
        if year == '2018':  # Check the year
            yield status_type, line  # Keep status type and line of record


if __name__ == '__main__':
    MapReduceBinning.run()
