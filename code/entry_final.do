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
clear all
set more off
set seed 123456
set matsize 8000

//cd "CHANGE TO DIRECTORY WHERE FILES ARE SAVED"
use "entry_ind_dun_l.dta" 

local contr ln_tot_biz_city_1880 lnpop_80 rail10 river10 
local pos dum_po20SRSN

************
*Table 1
************
eststo clear
eststo: quietly estpost summarize new_1880 new_1890 ihs_growth_8090 dum_po20SRSN city_pop_imputed_1880 tot_biz_city_1880  rail10 river10 _20km_stock_mopo_1880 external_finance industry_tel_use_prop n_journ_outcali perc_pat_iss, detail
esttab, cells ("  min(fmt(2)) p25(fmt(2)) mean(fmt(2)) p50(fmt(2)) p95(fmt(2)) max(fmt(2)) " ) compress label , using "tables/des_stats_entry.tex", replace

***********
*Table 2
***********

eststo clear
eststo: reghdfe ihs_growth_8090  `pos', absorb(county_id industry_id) vce(cluster city_county_id)
eststo: reghdfe ihs_growth_8090  `pos' ln_tot_biz_city_1880, absorb(county_id industry_id) vce(cluster city_county_id)
eststo: reghdfe ihs_growth_8090  `pos' ln_tot_biz_city_1880 lnpop_80 , absorb(county_id industry_id) vce(cluster city_county_id)
eststo: reghdfe ihs_growth_8090  `pos' ln_tot_biz_city_1880 lnpop_80 rail10 river10 , absorb(county_id industry_id) vce(cluster city_county_id)
esttab using "tables/entry_main.tex", keep(`pos') se(3) b(3) stat(N widstat, labels("N" "F" )) nonotes booktabs label noconstant star(* 0.10 ** 0.05 *** 0.01) replace


************
*Table 3
***********

eststo clear
eststo: logit dum_po20SRSN post_routes_iv_green `contr' i.county_id i.industry_id , vce(cluster county_id)
eststo: ivreghdfe ihs_growth_8090  (`pos' = post_routes_iv_green )  `contr'   , absorb(county_id industry_id) cluster(city_county_id) first
eststo: ivreghdfe ihs_growth_8090  (`pos' = post_routes_iv_green )  `contr' dist_calinht_km  dist_spanishht_km  , absorb(county_id industry_id) cluster(city_county_id) first
esttab using "tables/entry_iv.tex", se(3) b(3) keep(post_routes_iv_green `pos') stats(N, labels("N Observations" "r2 R Squared")) nonotes booktabs label noconstant star(* 0.10 ** 0.05 *** 0.01) replace


************
*Table 4
***********

eststo clear
eststo: reghdfe ihs_growth_8090  c.`pos'##i.mopo_d `contr', absorb(county_id industry_id) vce(cluster city_county_id)
eststo: reghdfe ihs_growth_8090  c.`pos'##c.external_finance `contr', absorb(county_id) vce(cluster city_county_id)
eststo: reghdfe ihs_growth_8090  c.`pos'##c.industry_tel_use_prop `contr', absorb(county_id) vce(cluster county_id)
eststo: reghdfe ihs_growth_8090  c.`pos'##i.journout  `contr' n_journ_cali, absorb(county_id) vce(cluster city_county_id )
eststo: reghdfe ihs_growth_8090  c.`pos'##c.perc_pat_iss  `contr' , absorb(county_id) vce(cluster city_county_id )
esttab using "tables/entry_mechanisms.tex", se(3) b(3) drop(`contr') stats(N, labels("N Observations" "r2 R Squared")) nonotes booktabs label noconstant star(* 0.10 ** 0.05 *** 0.01) replace



