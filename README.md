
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

Script output:

```
2025-08-14 18:08:29.192624: Starting tests...
2025-08-14 18:08:29.192763: Creating 100000 objects...
2025-08-14 18:16:05.917687: 100000 objects created in 455.7577 sec
2025-08-14 18:17:54.793217: VLV search: in 108.8754 sec
2025-08-14 18:17:54.793366: Start iteration 1. Creating 25000 objects...
2025-08-14 18:19:55.941122: 25000 objects created in 120.9200 sec
2025-08-14 18:22:04.142619: VLV search: in 128.1932 sec
2025-08-14 18:22:04.143042: Start iteration 2. Creating 25000 objects...
2025-08-14 18:24:02.114375: 25000 objects created in 117.7652 sec
2025-08-14 18:26:59.664056: VLV search: in 177.5482 sec
2025-08-14 18:26:59.664219: Start iteration 3. Creating 25000 objects...
2025-08-14 18:28:55.495071: 25000 objects created in 115.6137 sec
2025-08-14 18:32:09.497397: VLV search: in 194.0008 sec
2025-08-14 18:32:09.497574: Start iteration 4. Creating 25000 objects...
2025-08-14 18:34:12.889715: 25000 objects created in 123.0147 sec
2025-08-14 18:38:37.262697: VLV search: in 264.3714 sec
2025-08-14 18:38:37.262842: All tests are done!
```
