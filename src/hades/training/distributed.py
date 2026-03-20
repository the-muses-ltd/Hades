"""Distributed training utilities."""

import os
from typing import Any, Optional

import structlog

logger = structlog.get_logger(__name__)


class DistributedConfig:
    """Configuration for distributed training."""

    def __init__(self) -> None:
        self.world_size = int(os.environ.get("WORLD_SIZE", "1"))
        self.rank = int(os.environ.get("RANK", "0"))
        self.local_rank = int(os.environ.get("LOCAL_RANK", "0"))
        self.master_addr = os.environ.get("MASTER_ADDR", "localhost")
        self.master_port = os.environ.get("MASTER_PORT", "29500")
        self.backend = os.environ.get("DIST_BACKEND", "nccl")

    @property
    def is_distributed(self) -> bool:
        return self.world_size > 1

    @property
    def is_main_process(self) -> bool:
        return self.rank == 0


def setup_distributed(config: Optional[DistributedConfig] = None) -> DistributedConfig:
    """Initialize distributed training environment.

    Returns:
        DistributedConfig with current process information.
    """
    if config is None:
        config = DistributedConfig()

    if not config.is_distributed:
        logger.info("running_single_process_training")
        return config

    try:
        import torch.distributed as dist

        if not dist.is_initialized():
            dist.init_process_group(
                backend=config.backend,
                init_method=f"tcp://{config.master_addr}:{config.master_port}",
                world_size=config.world_size,
                rank=config.rank,
            )
            logger.info(
                "distributed_training_initialized",
                rank=config.rank,
                world_size=config.world_size,
                backend=config.backend,
            )
    except ImportError:
        logger.warning("torch_not_available_for_distributed_training")

    return config


def cleanup_distributed() -> None:
    """Clean up distributed training resources."""
    try:
        import torch.distributed as dist

        if dist.is_initialized():
            dist.destroy_process_group()
            logger.info("distributed_training_cleaned_up")
    except ImportError:
        pass


def wrap_model_distributed(model: Any, config: DistributedConfig) -> Any:
    """Wrap a PyTorch model for distributed training.

    Args:
        model: PyTorch model to wrap.
        config: Distributed training configuration.

    Returns:
        DistributedDataParallel wrapped model if distributed, otherwise original model.
    """
    if not config.is_distributed:
        return model

    try:
        import torch
        import torch.nn as nn
        from torch.nn.parallel import DistributedDataParallel

        if isinstance(model, nn.Module):
            device = torch.device(f"cuda:{config.local_rank}" if torch.cuda.is_available() else "cpu")
            model = model.to(device)
            model = DistributedDataParallel(model, device_ids=[config.local_rank])
            logger.info("model_wrapped_for_distributed", device=str(device))
    except ImportError:
        logger.warning("torch_not_available_for_model_wrapping")

    return model
