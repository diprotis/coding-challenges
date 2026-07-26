from argparse import ArgumentParser


parser = ArgumentParser(prog="parse", description="Parse command-line arguments")

parser.add_argument("-n", "--number", type=int, help="an integer number")

print(parser.parse_args())