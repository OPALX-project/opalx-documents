#!/bin/sh
clang++ -O3 -std=c++14 -Wno-deprecated-builtins -Wno-deprecated-declarations \
 -Ilegacy/include -I/Users/adelmann/OPAL-2022.1/include/Physics -I/Users/adelmann/OPAL-2022.1/include old-cof-probe.cpp \
 -L/Users/adelmann/OPAL-2022.1/lib -Wl,-rpath,/Users/adelmann/OPAL-2022.1/lib \
 -lOPAL -lippl -lboost_filesystem -lboost_system -lboost_timer \
 -lmpi_cxx -lmpi -lH5hut -lhdf5 -lgsl -lgslcblas -lz -o old-cof-probe
