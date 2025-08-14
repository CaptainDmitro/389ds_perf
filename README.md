
----------
* [Prerequirements](#Prerequirements)
* [Launching](#Launching)  

Prerequirements
----------
    sudo apt-get install python3-pip
    python3 -m pip install --upgrade pip
    python3 -m pip install ldap3

Launching
-----------------
1. Run `docker/start.sh` to run and set up 389ds
2. Configure credential variables in `test.py` (HOST, PORT, PASSWORD etc.)
3. Once 389ds started and ready to accept connections run script:


    `python3 test.py`
