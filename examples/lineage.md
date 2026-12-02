# Lineage

Real output from testing, unedited. The researcher wrote in English, so the reply is in English. The agent searched the web and opened the sources before writing.

We spot-checked four of the most recent and most error-prone claims against the sources: the Much Ado About Noising paper (arXiv 2512.01809, ICLR 2026), π\*0.6 at RSS 2026, He et al. (arXiv 2505.05787, ICLR 2026), and the OpenVLA-OFT LIBERO numbers (Table I: 95.3 for L1 regression vs 95.4 for a diffusion head in the matched setting). All four held up. The other links were not individually checked.

---

**Researcher:** lineage: diffusion policies for robot manipulation. Who's pushing this and how did we get here?

**Claude:**

Lineage: diffusion policies for manipulation, i.e. a policy that outputs a chunk of future actions by iterative denoising (lately flow matching), conditioned on what the robot sees.

**Timeline**
- **2021 · [Implicit BC](https://proceedings.mlr.press/v164/florence22a.html)** (Florence et al., CoRL). Made multimodal, discontinuous demonstrations the central problem in behavior cloning. Its energy-based fix is where this line hit a dead end. Training needs negative samples, and Chi et al. later show IBC's eval success oscillating while its training loss falls smoothly ([RSS paper](https://roboticsproceedings.org/rss19/p026.pdf), Fig. 7).
- **2022 · [Diffuser](https://arxiv.org/abs/2205.09991)** (Janner et al., ICML). Plans by denoising a whole state-action trajectory. Diffusion Policy later kept its 1D temporal CNN but dropped the joint trajectory and the inpainting-based goal conditioning.
- **2022-23 · [Diffusion-QL](https://arxiv.org/abs/2208.06193) and [Pearce et al.](https://arxiv.org/abs/2301.10677)** (both ICLR 2023). The denoiser itself becomes the policy p(a|s). Diffusion-QL uses it for offline RL; Pearce et al. use it to imitate human behaviour in a 3D game and a simulated robot task.
- **2023 · [Diffusion Policy](https://roboticsproceedings.org/rss19/p026.html)** (Chi et al., RSS). This is the recipe people mean today. It denoises a 16-step action sequence conditioned on images, executes 8 steps, then re-plans, all in position control. At the same RSS, [ACT](https://roboticsproceedings.org/rss19/p016.html) reached action chunking with a CVAE transformer instead.
- **2024 · [Octo](https://octo-models.github.io/) → [π0](https://arxiv.org/abs/2410.24164)**. The denoiser becomes the action head of a generalist model. Octo trains a diffusion head on 800k Open X-Embodiment episodes. π0 puts a ~300M flow-matching action expert on a 3B PaliGemma VLM and trains on 10k+ hours.
- **2025 · [TRI Large Behavior Models](https://toyotaresearchinstitute.github.io/lbm1/)** (Science Robotics 2026). The same recipe becomes a multitask diffusion transformer trained on ~1,700 h and tested with blind A/B trials and sequential hypothesis tests. Pretraining helps, and gains grow predictably with data scale and diversity.

**Who is pushing it now** (what each group optimizes for is my read)
- **[Shuran Song](https://shurans.github.io/)**, Stanford REAL: [DynaGuide](https://arxiv.org/abs/2506.13922) (NeurIPS 2025), [UMI-on-Air](https://arxiv.org/abs/2510.02614) (ICRA 2026). Works on what surrounds the policy: data-collection hardware (her page lists a string of UMI variants) and guidance that steers the sampler at test time.
- **[TRI](https://toyotaresearchinstitute.github.io/lbm1/)**, which co-authored Diffusion Policy: [LBM](https://arxiv.org/abs/2507.05331), [STEP](https://www.roboticsproceedings.org/rss21/p077.html) (RSS 2025, with Princeton). Optimizes for evaluation you can trust: blind trials, sequential tests, confidence intervals.
- **[Physical Intelligence](https://huggingface.co/physical-intelligence)**: [π0](https://arxiv.org/abs/2410.24164) (RSS 2025), [RTC](https://arxiv.org/abs/2506.07339) (NeurIPS 2025). Optimizes for scale and deployment. They treat the action head as a swappable part (flow in π0, tokens in FAST below) and fix its latency at inference time: RTC inpaints the next chunk while the current one runs.
- **[Max Simchowitz](https://msimchowitz.github.io)**, CMU MLD: [Pitfalls of IL with continuous actions](https://proceedings.mlr.press/v291/simchowitz25a.html) (COLT 2025), [Much Ado About Noising](https://proceedings.iclr.cc/paper_files/paper/2026/hash/9299ca9ed58731945e934adb5b71728c-Abstract-Conference.html) (ICLR 2026). Theory: explain why chunking and generative policies help, then test minimal alternatives against them.

**Open fights**
- *Distribution or iteration?* Chi et al. lead with multimodality. [OpenVLA-OFT](https://arxiv.org/abs/2502.19645) (RSS 2025) gets 95.3% on LIBERO with L1 regression vs 95.4% with a diffusion head, at far lower latency. Much Ado traces the gain to supervised iterative steps plus some noise, not to multimodality. [He et al.](https://arxiv.org/abs/2505.05787) (ICLR 2026) argue that with little data, Diffusion Policy acts as a lookup table over training chunks.
- *Tokens or flows inside VLAs?* [FAST](https://roboticsproceedings.org/rss21/p012.html) (RSS 2025, also Physical Intelligence) gets autoregressive action tokens to match diffusion VLAs with up to 5x less training time.
- *How to put RL on top?* [DPPO](https://proceedings.iclr.cc/paper_files/paper/2025/hash/c0749c39aaff9e9e4c91f7118bf21b1e-Abstract-Conference.html) (ICLR 2025) runs PPO through the denoising chain, treating it as an inner MDP. [π\*0.6](https://www.roboticsproceedings.org/rss22/p087.html) (RSS 2026) conditions the policy on advantages instead.

**Read first**
1. Chi et al., [IJRR version](https://arxiv.org/abs/2303.04137): the recipe, plus the ablations everyone argues with (action horizon, position vs velocity control, IBC's instability).
2. Pan et al., [Much Ado About Noising](https://arxiv.org/abs/2512.01809): the sharpest current test of which part of that recipe carries the weight. Read it right after the first.

Want any entry expanded?
