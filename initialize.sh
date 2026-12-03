#wat moet er gebeuren?
#we moeten het systeem instaleren.
#dit omvat:

#clonen van de juiste repo
git clone https://github.com/SampersS/OiramDistributed.git && OiramDistributed/intialize.sh
cd OiramDistributed
python -m venv venv
pip install -r requirements.txt

