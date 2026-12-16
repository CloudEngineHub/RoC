# Third-party source

The policy implementation derives from FastWAM ([MIT](LICENSE)). Wan, DiffSynth, and the files with NVIDIA headers use [Apache-2.0](licenses/Apache-2.0.txt). The rotation utilities derive from PyTorch3D under [BSD-3-Clause](licenses/PyTorch3D-BSD.txt).

RoC initializes the policy with pretrained [FastWAM](https://arxiv.org/abs/2603.16666) weights and adds visual memory and subtask conditioning.
