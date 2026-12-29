#!/bin/sh
# DeepCubeAI no está en arXiv: se baja del sitio de la revista. Uso: sh 1b_deepcubeai.sh  ->  textos/s2_0367b1f4541e.txt
mkdir -p textos && curl -sSf -o textos/dca.pdf https://rlj.cs.umass.edu/2024/papers/RLJ_RLC_2024_225.pdf && pdftotext textos/dca.pdf textos/s2_0367b1f4541e.txt && rm textos/dca.pdf
