#!/bin/bash
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get -o Acquire::Retries=3 update
apt-get -y --no-install-recommends install build-essential python3-venv python3-dev git zip unzip openjdk-17-jdk-headless autoconf libtool pkg-config zlib1g-dev libncurses-dev cmake libffi-dev libssl-dev automake autopoint gettext patch wget curl ca-certificates ccache libltdl-dev
python3 -m venv /opt/env
source /opt/env/bin/activate
pip install buildozer==1.6.0 cython==0.29.37 setuptools==75.8.0 wheel

