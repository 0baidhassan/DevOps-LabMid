## Assignment 3 — Jenkins CI

Ubaid Hassan | FA23-BSE-026 | CSC418

### Setup and execution

1. Install Git, Python 3.11 or newer, and Docker Desktop. Clone this repository
   and open PowerShell in the project directory.
2. Run `python -m pip install -r requirements.txt`. Use `python app.py` to
   open the portal at http://localhost:5000. Run `python -m pytest -v tests`
   to check the three submission tests locally.
3. Run the Jenkins controller and agent in separate Docker containers on
   `fa23-bse-026-jenkins-network`. Each has a limit of 1 CPU and 1 GiB RAM.
   The controller uses `jenkins/jenkins:lts-jdk21`, publishes
   `127.0.0.1:8081:8080`, and mounts `fa23-bse-026-jenkins-home`
   at `/var/jenkins_home`. Set its built-in executors to 0.
4. Build the agent image with
   `docker build -f Dockerfile.agent -t fa23-bse-026-agent-image .`.
   In Jenkins, create a permanent agent named and labeled `fa23-bse-026-linux`
   with one executor and remote root `/home/jenkins/agent`. Run the image
   on the same Docker network, mount `fa23-bse-026-agent-workspace` at that
   path, and connect by WebSocket using the node secret and controller URL
   `http://fa23-bse-026-jenkins-controller:8080/`.
5. Run `python receiver.py` in a separate Windows terminal and leave it open.
   The receiver listens on port 5001. In Jenkins, save its matching token as
   a Secret text credential with ID `fa23-bse-026-report-token`.
6. Create `fa23-bse-026-assignment-pipeline` using **Pipeline script from SCM**.
   Select Git, repository `https://github.com/0baidhassan/DevOps-LabMid.git`,
   branch `*/main`, and script path `Jenkinsfile`. Use a shallow clone of
   depth 1 and disable lightweight checkout, as used in the demonstration.
7. Run the first build manually. Jenkins then polls GitHub every two minutes.
   The agent runs pytest, archives `results.xml` and `report-output.json`,
   and sends the JSON to `http://host.docker.internal:5001/report`.
   The Windows receiver saves `test-report.json`, including when a test fails.

### Demonstrated results

| Build | Result |
|---|---|
| #3 | Original working version: 3 passed, 0 failed |
| #4 | Deliberate HTTPS validation defect: 2 passed, 1 failed; receiver saved the failed report |
| #5 | Validation restored: 3 passed, 0 failed |
| #6 | Waited while the agent was offline, then completed successfully after restart |