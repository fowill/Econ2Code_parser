**********************************
**************README**************
**********************************

Manuscript title:You’ve Got Mail! The Late 19th Century US Postal Service Expansion, Firm Creation, and Firm Performance
Author(s): Astrid Marinoni & Maria Roche

This paper relies on data, and all data necessary to reproduce the results of the paper are included. The authors will provide code and de-identified data to replicate all of the main tables in the manuscript. Most of the dataset is sourced from the historic R.G. Dun & Co. credit reports which are hosted at the Harvard Library in Boston. Specific details about other additional data used in the analyses (e.g., control variables, etc.) and their source is included in the text of the paper.

Variable Dictionary
You can find the dictionary file in the replication folder in a file named variable_dictionary.txt

Computational Requirement 
The results have been obtained with STATA18 with the following packages installed:

[1] package reghdfe from http://fmwww.bc.edu/repec/bocode/r
      'REGHDFE': module to perform linear or instrumental-variable regression absorbing any number of high-dimensional fixed effects

[2] package ppmlhdfe from http://fmwww.bc.edu/repec/bocode/p
      'PPMLHDFE': module for Poisson pseudo-likelihood regression with multiple levels of fixed effects

[3] package ftools from http://fmwww.bc.edu/repec/bocode/f
      'FTOOLS': module to provide alternatives to common Stata commands optimized for large datasets

[4] package leebounds from http://fmwww.bc.edu/repec/bocode/l
      'LEEBOUNDS': module for estimating Lee (2009) treatment effect bounds

[5] package plausexog from http://fmwww.bc.edu/repec/bocode/p
      'PLAUSEXOG': module to implement Conley et al's plausibly exogenous bounds

[6] package tf from http://www.princeton.edu/~davidlee/wp
tf. additional option for ivreg2: tF crticial values and adjustments


Program Code
In the data replication folder you will find two do files that replicate all the main tables in the paper:
- entry_final.do is needed to replicate tables from 1 to 4
- performance_final.do replicates tables 5 to 7
