*********************************************************************************************************************************
*								You’ve Got Mail! The Late 19th Century US Postal Service
*                                     Expansion, Firm Creation, and Firm Performance
*********************************************************************************************************************************
											*********************************************
											*			version: June 2024		 	    *
											*		astrid.marinoni@scheller.gatech.edu *
											*				mroche@hbs.edu				*
											*********************************************


*******************
*Setup
*******************
set seed 123456
set matsize 8000


clear all
set more off

//cd "CHANGE TO DIRECTORY WHERE FILES ARE SAVED"
use "performance_l.dta"

local pos dum_po20SRSN
local contr lnpop_80 ln_tot_biz_city_1880 rail10 river10 
local biz_contr multi_est_1880 multi_founder_1880 family_biz_1880  i.ethn
local cities dist_to_sacram dist_to_sf


*******************
*Table 5
*******************

eststo clear
eststo: quietly estpost summarize growth_dum pecu_strength_N_1880 pecu_strength_N_1890 dum_po20SRSN pop_80 rail10 river10 ind_con dif_biz mopo_d industry_tel_use_prop n_journ_outcali seeds african asian european hispanic if growth_dum!=., detail

esttab, cells ("  min(fmt(2)) p25(fmt(2)) mean(fmt(2)) p50(fmt(2)) p95(fmt(2)) max(fmt(2)) " ) compress label , using "tables/perf_des_stats.tex", replace

*******************
*Table 6 
*******************
eststo clear 
probit growth_dum `pos' `contr' `biz_contr'  i.county_id i.industry_id ,  vce(cluster city_county_id)     
eststo: margins, dydx(*) post  

eststo: ologit pos_cat `pos' `contr' `biz_contr'  i.county_id i.industry_id ,  vce(cluster city_county_id)       
eststo: reg diff_pec   `pos' `contr' `biz_contr'  i.county_id i.industry_id ,  vce(cluster city_county_id)

probit decreasep_dum `pos' `contr' `biz_contr'  i.county_id i.industry_id ,  vce(cluster city_county_id)  
eststo: margins, dydx(*) post 
			   
eststo: reg midpoint_delta `pos' `contr' `biz_contr'  i.county_id i.industry_id ,  vce(cluster city_county_id)  

probit survived_to_90 `pos' `contr' `biz_contr'  i.county_id i.industry_id ,  vce(cluster city_county_id)  
eststo: margins, dydx(*) post 

esttab using "tables/perf_main.tex", label replace keep(`pos') booktabs title(OLS Regression Table \label{ols})  addnote ("NOTES")  star(* 0.10 ** 0.05 *** 0.01)  noconstant se stats(N  cdf jp r2 , labels("Observations" "First Stage Fstats" "Hansen's J p-value" "R-Sq."))

*******************
*Table 7 
*******************

gen int_dif_biz = dum_po20SRSN*dif_biz
gen int_indcon = dum_po20SRSN*ind_con
gen int_mopo_d = dum_po20SRSN*mopo_d
gen int_industry_tel = dum_po20SRSN*industry_tel_use_prop
gen int_journout = dum_po20SRSN*journout
gen int_seeds = dum_po20SRSN*seeds

eststo clear
probit growth_dum dum_po20SRSN ind_con int_indcon `contr'  `biz_contr' `cities'  i.county_id,  vce(cluster city_county_id)
eststo: margins, dydx(*) post  

probit growth_dum dum_po20SRSN dif_biz int_dif_biz `contr'  `biz_contr' `cities'   i.county_id,  vce(cluster city_county_id)
eststo: margins, dydx(*) post  

probit growth_dum dum_po20SRSN int_mopo_d mopo_d `contr' `biz_contr' `cities' i.county_id ,  vce(cluster city_county_id)
eststo: margins, dydx(*) post  

probit growth_dum dum_po20SRSN industry_tel_use_prop int_industry_tel `contr' `biz_contr' `cities' i.county_id ,  vce(cluster city_county_id)
eststo: margins, dydx(*) post  

probit growth_dum dum_po20SRSN journout int_journout `contr' `biz_contr' `cities' i.county_id ,  vce(cluster city_county_id)
eststo: margins, dydx(*) post  

probit growth_dum dum_po20SRSN seeds int_seeds `contr' `biz_contr' `cities'  i.county_id ,  vce(cluster city_county_id)
eststo: margins, dydx(*) post  

esttab using "tables/perf_heterog.tex", label replace booktabs title(OLS Regression Table \label{perf_het}) addnote ("NOTES")  star(* 0.10 ** 0.05 *** 0.01)  noconstant se stats(N r2 , labels("Observations"  "R-Sq.")), 

