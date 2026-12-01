
FROM gradle:7.6-jdk17
COPY --chown=gradle:gradle . /home/gradle/src
WORKDIR /home/gradle/src
CMD ["gradle", "run", "--no-daemon"]
