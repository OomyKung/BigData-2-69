from mrjob.job import MRJob


class MapReduceFilter(MRJob):
    def mapper(self, _, line):
        data = line.split(',')  # Data is a list of values in each line of a file
        if data[1].strip() == 'status_type':  # Skip the header row
            return
        status_type = data[1].strip()  # Get the status type
        num_reactions = int(data[3].strip())  # Get the number of reactions
        year = data[2].strip().split()[0].split('/')[2]  # Get the year
        if year == '2018' and num_reactions > 2000:  # Check the year and number of reactions
            yield status_type, num_reactions  # Keep status type and number of reactions


if __name__ == '__main__':
    MapReduceFilter.run()
