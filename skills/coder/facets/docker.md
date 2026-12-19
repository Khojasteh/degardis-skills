---
title: Docker
category: Infrastructure and delivery
x-claim-provenance:
- claim: For ADD and COPY the build cache is invalidated when the metadata of the files involved changes, with modification time ignored; the cache for RUN instructions is not invalidated automatically between builds and is matched on the command string; once the cache is invalidated, all subsequent instructions are rebuilt.
  source: https://docs.docker.com/build/cache/invalidation/
- claim: Build arguments and environment variables persist in the final image and are inappropriate for passing secrets to a build; secret mounts and SSH mounts expose secrets to a build without baking them into the image.
  source: https://docs.docker.com/build/building/secrets/
- claim: A shell-form ENTRYPOINT starts as a subcommand of /bin/sh -c, which does not pass signals, so the executable is not PID 1 and does not receive SIGTERM from docker stop; only the last CMD and the last ENTRYPOINT in a Dockerfile take effect.
  source: https://docs.docker.com/reference/dockerfile/
- claim: Image tags are mutable, meaning a publisher can update a tag to point to a new image, and pinning an image to a digest fixes the exact image.
  source: https://docs.docker.com/build/building/best-practices/
---

An image is built instruction by instruction, each producing a layer the build cache can reuse, so what a build does depends on what the cache already holds as well as on the Dockerfile. `COPY` and `ADD` are rebuilt when the files they take change. A `RUN` instruction is matched on its command string alone: `RUN apt-get update` is not run again on a later build while its text is unchanged, so a cached layer can hold a package index, a download, or a clone from an earlier day. Once one instruction misses the cache, every instruction after it is rebuilt, which makes instruction order a cost decision, and a build that passes locally from a warm cache is not evidence about a clean one.

What goes into a layer stays in the image. A file added in one layer and deleted in a later one is still in the earlier layer, and the values of `ARG` and `ENV` persist in the image and its history, so neither carries a secret safely; a secret mount gives a build step a secret without storing it. In a multi-stage build only what the final stage copies in reaches the shipped image.

A tag names whatever image its publisher last pointed it at, `latest` included, so a base image referenced by tag can change between builds with no change to the Dockerfile; a digest names one image. The architecture an image was built for is part of its identity, and an image built on one architecture may not run on another.

How a container's main process is started decides whether it can stop cleanly. In the shell form of `ENTRYPOINT` the command runs under `/bin/sh -c`, the shell is process 1, and the program does not receive the `SIGTERM` that `docker stop` sends, so it is killed after the grace period instead of shutting down; the exec form runs the program as process 1. Only the last `CMD` and the last `ENTRYPOINT` in a Dockerfile take effect. A container runs as root unless the image or the run says otherwise, and its writable layer is discarded with it: state that must outlive the container lives in a volume or outside it.

Build context, `.dockerignore`, build arguments, target stage, platform, and the builder in use all change the result, and a Compose file or an orchestrator can override the image's command, environment, user, and mounts. Evidence about a containerized change therefore comes from building the image the project's own way and running that image as it is deployed, not from running the program on the host.
