import os
import sys
import xml
import subprocess
import pandas as pd 
from config import simulationTime, startTime, stepTime, tram_to_tls_det_distance, sumoBinary

cooldownTime_list = [5]#length of the cooldown period
red_min_duration_coefficient_list = [0] #minimum red duration coefficient
mode = "fixed"
strategy = "pt_priority"
df_E3_final = pd.DataFrame()
df_tripinfo_final = pd.DataFrame()
df_edgedata_final = pd.DataFrame()

#xml2csv_path = "/Library/Frameworks/EclipseSUMO.framework/Versions/1.25.0/EclipseSUMO/share/sumo/tools/xml/xml2csv.py"
#SUMO_TOOLS = "/Library/Frameworks/EclipseSUMO.framework/Versions/1.25.0/EclipseSUMO/share/sumo/tools"
os.environ['SUMO_HOME'] = "/usr/share/sumo"

sumo_config_path = "DODE_1.sumocfg" 
sumoCmd = [sumoBinary, "-c", sumo_config_path, "--start", "--quit-on-end"]
if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
    from sumolib import checkBinary
else:
    sys.exit("Please declare environment variable 'SUMO_HOME'")

if not os.path.exists(sumo_config_path):
    sys.exit(f"Error: Config file not found at {sumo_config_path}")


import traci
from model import *
for cooldownTime in cooldownTime_list:
    for red_min_duration_coefficient in red_min_duration_coefficient_list:
        ## Skip phase + compensation case
        nfd_name_file_output= "spc_DODE_E3_output_pt_priority" 
        trips_name_file_output= "spc_tripinfo_pt_priority"
        edgedata_name_file_output="spc_edgedata_pt_priority"
        

        traci.start(sumoCmd)
        step = 0

        prio_requests = 0
        granted_prio = 0
        skipped_phases = 0
        granted_comp = 0

        tls_cooldown_status = genTLSdictionary()
        while traci.simulation.getTime() < simulationTime:
            traci.simulationStep()
            tramList = getTramList()
            for tram in tramList:
                tls_cooldown_status, prio_requests, granted_prio = tlsStateChange(tram, tls_cooldown_status, tram_to_tls_det_distance, red_min_duration_coefficient, prio_requests, granted_prio)
            tls_cooldown_status, skipped_phases, granted_comp  = cooldownUpdate_spc(tls_cooldown_status, cooldownTime, stepTime, skipped_phases, granted_comp)
            step += 1

        traci.close()
        #Renaming the files 
        str1 = str(cooldownTime)
        str2 = str(red_min_duration_coefficient)

        nfd_name = nfd_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("DODE_E3_output_fixed1.xml", nfd_name)
        subprocess.run(["python3", xml2csv_path, nfd_name + ".xml"])

        trips_name = trips_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("tripinfo_fixed_pt1.xml", trips_name)
        subprocess.run(["python3", xml2csv_path, trips_name + ".xml"])

        edgedata_name = edgedata_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("edgedata1.xml", edgedata_name)
        subprocess.run(["python3", xml2csv_path, edgedata_name + ".xml"])

        df_E3_spc = make_a_df(nfd_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, True, prio_requests, granted_prio, skipped_phases, granted_comp)
        df_tripinfo_spc = make_a_df(trips_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, True, prio_requests, granted_prio, skipped_phases, granted_comp)
        df_edgedata_spc = make_a_df(edgedata_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, True, prio_requests, granted_prio, skipped_phases, granted_comp)

        ## Skip phase + no compensation case
        nfd_name_file_output= "spnc_DODE_E3_output_pt_priority" 
        trips_name_file_output= "spnc_tripinfo_pt_priority"
        edgedata_name_file_output="spnc_edgedata_pt_priority"

        traci.start(sumoCmd)
        step = 0

        prio_requests = 0
        granted_prio = 0
        skipped_phases = 0
        granted_comp = 0

        tls_cooldown_status = genTLSdictionary()
        while traci.simulation.getTime() < simulationTime:
            traci.simulationStep()
            tramList = getTramList()
            for tram in tramList:
                tls_cooldown_status, prio_requests, granted_prio = tlsStateChange(tram, tls_cooldown_status, tram_to_tls_det_distance, red_min_duration_coefficient, prio_requests, granted_prio)
            tls_cooldown_status, skipped_phases, granted_comp  = cooldownUpdate_spnc(tls_cooldown_status, cooldownTime, stepTime, skipped_phases, granted_comp)
            step += 1

        traci.close()
        #Renaming the files 
        str1 = str(cooldownTime)
        str2 = str(red_min_duration_coefficient)

        nfd_name = nfd_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("DODE_E3_output_fixed1.xml", nfd_name)
        subprocess.run(["python3", xml2csv_path, nfd_name + ".xml"])

        trips_name = trips_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("tripinfo_fixed_pt1.xml", trips_name)
        subprocess.run(["python3", xml2csv_path, trips_name + ".xml"])

        edgedata_name = edgedata_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("edgedata1.xml", edgedata_name)
        subprocess.run(["python3", xml2csv_path, edgedata_name + ".xml"])

        df_E3_spnc = make_a_df(nfd_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, False, prio_requests, granted_prio, skipped_phases, granted_comp)
        df_tripinfo_spnc = make_a_df(trips_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, False, prio_requests, granted_prio, skipped_phases, granted_comp)
        df_edgedata_spnc = make_a_df(edgedata_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, False, prio_requests, granted_prio, skipped_phases, granted_comp)

        ## No skip phase + compensation case
        nfd_name_file_output= "nspc_DODE_E3_output_pt_priority" 
        trips_name_file_output= "nspc_tripinfo_pt_priority"
        edgedata_name_file_output="nspc_edgedata_pt_priority"

        traci.start(sumoCmd)
        step = 0

        prio_requests = 0
        granted_prio = 0
        skipped_phases = 0
        granted_comp = 0

        tls_cooldown_status = genTLSdictionary()
        while traci.simulation.getTime() < simulationTime:
            traci.simulationStep()
            tramList = getTramList()
            for tram in tramList:
                tls_cooldown_status, prio_requests, granted_prio = tlsStateChange(tram, tls_cooldown_status, tram_to_tls_det_distance, red_min_duration_coefficient, prio_requests, granted_prio)
            tls_cooldown_status, skipped_phases, granted_comp  = cooldownUpdate_nspc(tls_cooldown_status, cooldownTime, stepTime, skipped_phases, granted_comp)
            step += 1

        traci.close()
        #Renaming the files 
        str1 = str(cooldownTime)
        str2 = str(red_min_duration_coefficient)

        nfd_name = nfd_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("DODE_E3_output_fixed1.xml", nfd_name)
        subprocess.run(["python3", xml2csv_path, nfd_name + ".xml"])

        trips_name = trips_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("tripinfo_fixed_pt1.xml", trips_name)
        subprocess.run(["python3", xml2csv_path, trips_name + ".xml"])

        edgedata_name = edgedata_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("edgedata1.xml", edgedata_name)
        subprocess.run(["python3", xml2csv_path, edgedata_name + ".xml"])

        df_E3_nspc = make_a_df(nfd_name, red_min_duration_coefficient, cooldownTime, strategy, mode, False, True, prio_requests, granted_prio, skipped_phases, granted_comp)
        df_tripinfo_nspc = make_a_df(trips_name, red_min_duration_coefficient, cooldownTime, strategy, mode, False, True, prio_requests, granted_prio, skipped_phases, granted_comp)
        df_edgedata_nspc = make_a_df(edgedata_name, red_min_duration_coefficient, cooldownTime, strategy, mode, False, True, prio_requests, granted_prio, skipped_phases, granted_comp)

        ## No skip phase + no compensation case
        nfd_name_file_output= "nspnc_DODE_E3_output_pt_priority" 
        trips_name_file_output= "nspnc_tripinfo_pt_priority"
        edgedata_name_file_output="nspnc_edgedata_pt_priority"

        traci.start(sumoCmd)
        step = 0

        prio_requests = 0
        granted_prio = 0
        skipped_phases = 0
        granted_comp = 0

        tls_cooldown_status = genTLSdictionary()
        while traci.simulation.getTime() < simulationTime:
            traci.simulationStep()
            tramList = getTramList()
            for tram in tramList:
                tls_cooldown_status, prio_requests, granted_prio = tlsStateChange(tram, tls_cooldown_status, tram_to_tls_det_distance, red_min_duration_coefficient, prio_requests, granted_prio)
            tls_cooldown_status, skipped_phases, granted_comp  = cooldownUpdate_nspnc(tls_cooldown_status, cooldownTime, stepTime, skipped_phases, granted_comp)
            step += 1

        traci.close()
        #Renaming the files 
        str1 = str(cooldownTime)
        str2 = str(red_min_duration_coefficient)

        nfd_name = nfd_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("DODE_E3_output_fixed1.xml", nfd_name)
        subprocess.run(["python3", xml2csv_path, nfd_name + ".xml"])

        trips_name = trips_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("tripinfo_fixed_pt1.xml", trips_name)
        subprocess.run(["python3", xml2csv_path, trips_name + ".xml"])

        edgedata_name = edgedata_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
        rename_file("edgedata1.xml", edgedata_name)
        subprocess.run(["python3", xml2csv_path, edgedata_name + ".xml"])

        df_E3_nspnc = make_a_df(nfd_name, red_min_duration_coefficient, cooldownTime, strategy, mode, False, False, prio_requests, granted_prio, skipped_phases, granted_comp)
        df_tripinfo_nspnc = make_a_df(trips_name, red_min_duration_coefficient, cooldownTime, strategy, mode, False, False, prio_requests, granted_prio, skipped_phases, granted_comp)
        df_edgedata_nspnc = make_a_df(edgedata_name, red_min_duration_coefficient, cooldownTime, strategy, mode, False, False, prio_requests, granted_prio, skipped_phases, granted_comp)

        #Combining the dataframes
        df_E3_final = pd.concat([df_E3_final, df_E3_spc, df_E3_spnc, df_E3_nspc, df_E3_nspnc], ignore_index=True)
        df_tripinfo_final = pd.concat([df_tripinfo_final, df_tripinfo_spc, df_tripinfo_spnc, df_tripinfo_nspc, df_tripinfo_nspnc], ignore_index=True)
        df_edgedata_final = pd.concat([df_edgedata_final, df_edgedata_spc, df_edgedata_spnc, df_edgedata_nspc, df_edgedata_nspnc], ignore_index=True)

# Variant without priority
cooldownTime_list = [0]#length of the cooldown period
red_min_duration_coefficient_list = [0] #minimum red duration coefficient
strategy = "pt"
mode="fixed"

nfd_name_file_output= "DODE_E3_output_pt" 
trips_name_file_output= "tripinfo_pt"
edgedata_name_file_output="spc_edgedata_pt"

traci.start(sumoCmd)
step = 0

prio_requests = 0
granted_prio = 0
skipped_phases = 0
granted_comp = 0

tls_cooldown_status = genTLSdictionary()
while traci.simulation.getTime() < simulationTime:
    traci.simulationStep()
    tramList = getTramList()
    step += 1

traci.close()
#Renaming the files 
str1 = str(cooldownTime)
str2 = str(red_min_duration_coefficient)

nfd_name = nfd_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
rename_file("DODE_E3_output_fixed1.xml", nfd_name)
subprocess.run(["python3", xml2csv_path, nfd_name + ".xml"])

trips_name = trips_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
rename_file("tripinfo_fixed_pt1.xml", trips_name)
subprocess.run(["python3", xml2csv_path, trips_name + ".xml"])

edgedata_name = edgedata_name_file_output + "_" + str1 + "_" + str2 + "_" + mode
rename_file("edgedata1.xml", edgedata_name)
subprocess.run(["python3", xml2csv_path, edgedata_name + ".xml"])


df_E3_spc = make_a_df(nfd_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, True, prio_requests, granted_prio, skipped_phases, granted_comp)
df_tripinfo_spc = make_a_df(trips_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, True, prio_requests, granted_prio, skipped_phases, granted_comp)
df_edgedata_spc = make_a_df(edgedata_name, red_min_duration_coefficient, cooldownTime, strategy, mode, True, True, prio_requests, granted_prio, skipped_phases, granted_comp)

df_E3_final = pd.concat([df_E3_final, df_E3_spc], ignore_index=True)
df_tripinfo_final = pd.concat([df_tripinfo_final, df_tripinfo_spc], ignore_index=True)
df_edgedata_final = pd.concat([df_edgedata_final, df_edgedata_spc], ignore_index=True)










df_E3_final.to_csv('E3_output_1.csv', index=False)
df_tripinfo_final.to_csv('tripinfo_1.csv', index=False)
df_edgedata_final.to_csv('edgedata_1.csv', index=False)





