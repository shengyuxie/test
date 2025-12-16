#!/usr/bin/env python3

import sys
import os
import re
import difflib


class DmesgAnalyzer:
    def __init__(self, file1, file2):
        self.file1 = file1
        self.file2 = file2
        self.KW_LINUX   = "linux version"
        self.KW_GCC     = "gcc version"
        self.KW_ERR     = "CPU_SrcID#0_MC#1_Chan#1_DIMM#0"
        self.KW_64K     = "gran_size: 64k"
        self.KW_256K    = "gran_size: 256k"
        self.lines1 = []
        self.lines2 = []

        print(f"file1{file1},file2{file2}")
        self.validate_files()
        self.load_files()
        self.run_analysis()

    def validate_files(self):
        if not os.path.isfile(self.file1):
            print(f"Error: {self.file1}")
            sys.exit(1)
        if not os.path.isfile(self.file2):
            print(f"Error: {self.file2}")
            sys.exit(1)

    def load_files(self):
        with open(self.file1, 'r', encoding='utf-8') as f:
            self.lines1 = f.readlines()
        with open(self.file2, 'r', encoding='utf-8') as f:
            self.lines2 = f.readlines()

    def extract_versions(self):
        print("---------versions-----------")
        print(f"First file : {self.file1}")
        print("")
        for line in self.lines1:
            line_lower = line.lower()
            if self.KW_LINUX in line_lower:
                match = re.search(r"Linux version\s+([0-9.]+)", line)
                if match:
                    ver = match.group(1)
                    msg = f"Linux version: {ver}"
                    print(msg)


            if "gcc version" in line_lower:
                match = re.search(r"gcc version\s+([0-9.]+)", line)
                if match:
                    ver = match.group(1)
                    msg = f"gcc version: {ver}"
                    print(msg)

        print("")                
        print(f"Second file : {self.file2}")
        print("")
        for line in self.lines2:
            line_lower = line.lower()
            if self.KW_LINUX in line_lower:
                match = re.search(r"Linux version\s+([0-9.]+)",line) 
                if match:
                    ver = match.group(1)
                    msg = f"Linux version : {ver}"
                    print(msg)
                    
            if "gcc version" in line_lower:
                match = re.search(r"gcc version\s+([0-9.]+)", line)
                if match:
                    ver = match.group(1)
                    msg = f"gcc version: {ver}"
                    print(msg)


    def count_keyword_lines(self, lines, filename, keyword):
        count = 0
        for line in lines:
            if keyword.lower() in line.lower():
                count += 1
        return count
        
    def show_size(self):
        print("\n---------gran_size-----------")

        count1=self.count_keyword_lines(self.lines1, self.file1, self.KW_64K)
        count2=self.count_keyword_lines(self.lines1, self.file1, self.KW_256K)
        count3=self.count_keyword_lines(self.lines2, self.file2, self.KW_64K)
        count4=self.count_keyword_lines(self.lines2, self.file2, self.KW_256K)

        print(f"Found {count1} lines 'gran_size: 64k'  in {os.path.basename(self.file1)}")
        print(f"Found {count2} lines 'gran_size: 256k' in {os.path.basename(self.file1)}")
        print(f"Found {count3} lines 'gran_size: 64k'  in {os.path.basename(self.file2)}")
        print(f"Found {count4} lines 'gran_size: 256k' in {os.path.basename(self.file2)}")
        

    def show_differences(self):
        print("---------file differences-----------")
        differ = difflib.unified_diff(
            self.lines1,
            self.lines2,
            fromfile=self.file1,
            tofile=self.file2,
            n=0,
        )

        for line in differ:
            print(line)
            

    def error_codes(self):
        print("\n---------error_code-----------")
        pattern = r"000[0-9a-fA-F]:00[0-9a-fA-F]{2}"

        def scan_file(lines, filename):
            codes = []
            for idx, line in enumerate(lines, 1):
                if self.KW_ERR in line:
                    match = re.search(pattern, line)
                    if match:
                        code = match.group()
                        msg = f"err_code: {code} (line {idx})"
                        codes.append(msg)
                        print(f"{os.path.basename(filename)} -> {msg}")
            return codes

        # File 1
        codes1 = scan_file(self.lines1, self.file1)
        # File 2
        codes2 = scan_file(self.lines2, self.file2)


    def run_analysis(self):
        # Part 1: Version
        self.extract_versions()
        # Part 2: gran_size 
        self.show_size()
        # Part 3: File differences
        self.show_differences()
        # Part 4: Error codes
        self.error_codes()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(1)
    analyzer = DmesgAnalyzer(sys.argv[1], sys.argv[2])