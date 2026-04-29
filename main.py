import os
import sys
import traci
import xml
import subprocess

from model import *
from config import simulationTime, startTime, stepTime, cooldownTime_list, tram_to_tls_det_distance, sumoBinary, red_min_duration_coefficient_list, sumo_config_path, sumoCmd, titles

nfd_name_file_output= "DODE_E3_output_fixed_pt_priority" 
trips_name_file_output= "tripinfo_fixed_pt_priority"
edgedata_name_file_output="edgedata_fixed_pt_priority"

if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
    from sumolib import checkBinary
else:
    sys.exit("Please declare environment variable 'SUMO_HOME'")

if not os.path.exists(sumo_config_path):
    sys.exit(f"Error: Config file not found at {sumo_config_path}")


for cooldownTime in cooldownTime_list:
    for red_min_duration_coefficient in red_min_duration_coefficient_list:
        traci.start(sumoCmd)
        step = 0
        tls_cooldown_status = genTLSdictionary()

        while traci.simulation.getTime() < simulationTime:
            traci.simulationStep()
            tramList = getTramList()
            for tram in tramList:
                tls_cooldown_status = tlsStateChange(tram, tls_cooldown_status, tram_to_tls_det_distance, red_min_duration_coefficient)
            tls_cooldown_status = cooldownUpdate(tls_cooldown_status, cooldownTime, stepTime)

            step += 1

        traci.close()

        #Renaming the files (TO DO: Put the function into the model.py)
        str1 = str(cooldownTime)
        str2 = str(red_min_duration_coefficient)

        nfd_name = nfd_name_file_output + "_" + str1 + "_" + str2 
        rename_file("2DODE_E3_output_fixed.xml",nfd_name)
        subprocess.run(["python", "C:\\APPS\\Sumo\\sumo-1.24.0\\tools\\xml\\xml2csv.py", nfd_name+".xml"])
        trips_name = trips_name_file_output + "_" + str1 + "_" + str2 
        rename_file("tripinfo_fixed_pt.xml",trips_name)
        subprocess.run(["python","C:\\APPS\\Sumo\\sumo-1.24.0\\tools\\xml\\xml2csv.py", trips_name+".xml"])
        edgedata_name= edgedata_name_file_output + "_" + str1 + "_" + str2
        rename_file("edgedata.xml",edgedata_name)
        subprocess.run(["python","C:\\APPS\\Sumo\\sumo-1.24.0\\tools\\xml\\xml2csv.py", edgedata_name+".xml"])
        nfd_output(nfd_name+".csv", titles[0], cooldownTime, red_min_duration_coefficient)



