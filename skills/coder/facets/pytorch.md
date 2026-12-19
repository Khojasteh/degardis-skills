---
title: PyTorch
category: Framework and library
x-claim-provenance:
- claim: Completely reproducible results are not guaranteed across PyTorch releases, individual commits, or different platforms, and results may not be reproducible between CPU and GPU executions, even when using identical seeds.
  source: https://docs.pytorch.org/docs/2.16/notes/randomness.html
  scope: PyTorch 2.16 documentation, last updated Nov 20, 2026.
- claim: torch.load uses an unpickler under the hood and data from an untrusted source is never to be loaded; the weights_only parameter defaults to True.
  source: https://docs.pytorch.org/docs/2.16/generated/torch.load.html
  scope: PyTorch 2.16 documentation.
- claim: No-grad mode excludes operations from being recorded in the backward graph; evaluation mode is not a mechanism to disable gradient computation and is orthogonal to no-grad and inference mode, changing the behavior of modules such as Dropout and BatchNorm2d.
  source: https://docs.pytorch.org/docs/2.16/notes/autograd.html
  scope: PyTorch 2.16 documentation, last updated Nov 11, 2026.
---

A module carries a mode, and the mode changes what it computes. In training mode dropout zeroes activations at random and batch normalization uses the current batch's statistics and updates its running averages; in evaluation mode dropout does nothing and batch normalization uses the stored averages. `model.eval()` and `model.train()` switch that mode and have nothing to do with gradients, while `torch.no_grad()` and inference mode stop operations being recorded for differentiation and have nothing to do with the mode. Evaluating in training mode gives noisy results and alters the running statistics, and running a forward pass without disabling recording keeps the graph and its memory alive.

Gradients accumulate. `backward()` adds into each parameter's `.grad`, so a loop that does not clear gradients between steps trains on a running sum. Some operations modify tensors in place, and an in-place change to a tensor that the recorded graph still needs raises at backward time or, where no check catches it, changes the result.

Reproducibility has limits the code cannot remove. Fixing seeds does not guarantee identical results across PyTorch releases, platforms, or between CPU and GPU, and some operations are nondeterministic unless deterministic algorithms are requested, at a cost in speed or with an error where none exists. Data-loader workers have their own random state. A numeric difference after a change is therefore evidence of a behavioral change only against the run-to-run variation of the unchanged code in the same environment.

Devices and types are part of every tensor. Operands on different devices raise, mixed precision and default float types change numeric results, and moving a tensor to another device or type creates a new tensor. What a GPU run reports for time and memory depends on asynchronous execution: timing without synchronizing measures when work was queued, not when it finished.

A saved checkpoint is a serialized object. `torch.load` unpickles, so a file from an untrusted source is code to run; the `weights_only` default restricts what can be loaded, and its value is an explicit decision for each loading site. A state dictionary is tied to the module's parameter names, so renaming or restructuring a module breaks loading of existing checkpoints, and optimizer and scheduler state, the mode, and preprocessing are not part of it unless saved alongside.

Evidence about a training or model change comes from the resolved PyTorch build and its accelerator libraries, on the device type the project runs, with shapes, batch sizes, and data representative of the real ones, including the last short batch and a batch of one.
