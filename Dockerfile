FROM debian:trixie
RUN apt update && apt install -y debootstrap live-build
WORKDIR /build
COPY . .
RUN lb config && lb build