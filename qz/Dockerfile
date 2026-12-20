FROM ubuntu:22.04 AS build
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates g++ make qtbase5-dev qtbase5-private-dev qtquickcontrols2-5-dev qtconnectivity5-dev qtpositioning5-dev libqt5charts5-dev libqt5networkauth5-dev libqt5websockets5-dev libqt5texttospeech5-dev qtlocation5-dev qtmultimedia5-dev libqt5serialport5-dev qttools5-dev-tools && rm -rf /var/lib/apt/lists/*
# Fixed source revision for reproducible add-on builds. Update only after QZ review.
ARG QZ_REF=273199b03bec3e6f3ac1c6870e6184362bf17a31
RUN git clone https://github.com/cagnulein/qdomyos-zwift.git /src && cd /src && git checkout "$QZ_REF" && git submodule update --init src/smtpclient src/qmdnsengine tst/googletest
WORKDIR /src/src
RUN lrelease qdomyos-zwift.pro && qmake qdomyos-zwift.pro && make -j2
FROM ubuntu:22.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends python3 ca-certificates libqt5bluetooth5 libqt5widgets5 libqt5positioning5 libqt5xml5 libqt5charts5 libqt5networkauth5 libqt5websockets5 libqt5texttospeech5 libqt5location5 libqt5multimediawidgets5 libqt5multimedia5 libqt5serialport5 libqt5quickcontrols2-5 libqt5sql5 && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/src/qdomyos-zwift /usr/local/bin/qdomyos-zwift
COPY run.py /usr/local/lib/qz/run.py
ENV HOME=/data XDG_CONFIG_HOME=/data/config DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
WORKDIR /data
CMD ["python3", "/usr/local/lib/qz/run.py"]
