#!/bin/bash
set -eu
out=$1
shift
g++ -O3 -march=native -std=c++17 -ffast-math -fopenmp "$@" render.cpp -o "$out"
