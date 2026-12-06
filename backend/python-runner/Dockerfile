# The sandbox a student's Python program runs in (backend/src/qubit_notes/domain/programs.py): make python-runner
#
# The standard library, NumPy and bitsim, installed here when the image is built: a program has no network, so it
# can't install anything itself. NumPy is there for the numerical examples of engineering and science courses
# (vectors, matrices, simulations); its maths library uses one thread, the one CPU a program gets. bitsim
# (https://github.com/pockerman/bitsim) is the robot and drone simulation library that the robotics lessons use:
# its Python module is compiled in a first stage, so the compilers stay out of the sandbox. Programs run as an
# unprivileged user; the limits on them are set by `docker run`. Output isn't buffered, so what is printed to stdout
# and stderr comes in the order it was printed, and what a program printed before it was stopped isn't lost.
ARG BITSIM_VERSION=5.9.0

FROM python:3.13-alpine AS bitsim
ARG BITSIM_VERSION
RUN apk add --no-cache build-base cmake boost-dev eigen-dev spdlog-dev
# two compile jobs: each needs about 1 GB of memory
RUN CMAKE_BUILD_PARALLEL_LEVEL=2 pip wheel --no-cache-dir --no-deps -w /wheels \
    "bitsim @ https://github.com/pockerman/bitsim/archive/refs/tags/v${BITSIM_VERSION}.tar.gz"

FROM python:3.13-alpine

# bitsim's module links to spdlog and fmt
RUN apk add --no-cache libstdc++ spdlog
COPY --from=bitsim /wheels /wheels
RUN pip install --no-cache-dir numpy==2.5.5 /wheels/*.whl && rm -rf /wheels

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOME=/sandbox OPENBLAS_NUM_THREADS=1

RUN mkdir -p /sandbox && chown 10001:10001 /sandbox

USER 10001:10001
WORKDIR /sandbox
