import os
import time
import argparse

import torchvision
import torchvision.transforms as transforms
import torch
import torch.nn as nn
import torch.distributed as dist


class ConvNet(nn.Module):
    def __init__(self, num_classes=10):
        super(ConvNet, self).__init__()
        self.layer1 = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=5, stride=1, padding=2),
            nn.BatchNorm2d(16),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
        )
        self.layer2 = nn.Sequential(
            nn.Conv2d(16, 32, kernel_size=5, stride=1, padding=2),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
        )
        self.fc = nn.Linear(7 * 7 * 32, num_classes)

    def forward(self, x):
        out = self.layer1(x)
        out = self.layer2(out)
        out = out.reshape(out.size(0), -1)
        out = self.fc(out)
        return out


def prepare():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-e",
        "--epochs",
        default=3,
        type=int,
        metavar="N",
        help="number of total epochs to run",
    )
    parser.add_argument(
        "-b",
        "--batch_size",
        default=32,
        type=int,
        metavar="N",
        help="number of batchsize",
    )
    parser.add_argument(
        "--workers",
        default=2,
        type=int,
        help="number of DataLoader worker processes per training process",
    )
    return parser.parse_args()


def get_ddp_generator(seed=3407):
    local_rank = int(os.environ["LOCAL_RANK"])
    generator = torch.Generator()
    generator.manual_seed(seed + local_rank)
    return generator


def train(model, train_dloader, criterion, optimizer):
    model.train()
    for images, labels in train_dloader:
        outputs = model(images)
        loss = criterion(outputs, labels)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()


def test(model, test_dloader):
    local_rank = int(os.environ["LOCAL_RANK"])
    model.eval()
    size = torch.tensor(0.0)
    correct = torch.tensor(0.0)

    with torch.no_grad():
        for images, labels in test_dloader:
            outputs = model(images)
            size += images.size(0)
            correct += (outputs.argmax(1) == labels).sum()

    dist.reduce(size, 0, op=dist.ReduceOp.SUM)
    dist.reduce(correct, 0, op=dist.ReduceOp.SUM)

    if local_rank == 0:
        acc = correct / size
        print(f"Accuracy is {acc:.2%}")


def main(args):
    dist.init_process_group(backend="gloo")

    local_rank = int(os.environ["LOCAL_RANK"])
    model = ConvNet()
    model = nn.SyncBatchNorm.convert_sync_batchnorm(model)
    model = nn.parallel.DistributedDataParallel(model)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.SGD(model.parameters(), lr=1e-4)

    train_dataset = torchvision.datasets.MNIST(
        root="./data",
        train=True,
        transform=transforms.ToTensor(),
        download=True,
    )
    train_sampler = torch.utils.data.distributed.DistributedSampler(train_dataset)
    train_dloader = torch.utils.data.DataLoader(
        dataset=train_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.workers,
        pin_memory=False,
        sampler=train_sampler,
        generator=get_ddp_generator(),
    )

    test_dataset = torchvision.datasets.MNIST(
        root="./data",
        train=False,
        transform=transforms.ToTensor(),
        download=True,
    )
    test_sampler = torch.utils.data.distributed.DistributedSampler(test_dataset)
    test_dloader = torch.utils.data.DataLoader(
        dataset=test_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.workers,
        pin_memory=False,
        sampler=test_sampler,
    )

    for epoch in range(args.epochs):
        if local_rank == 0:
            print(f"begin training of epoch {epoch + 1}/{args.epochs}")
        train_dloader.sampler.set_epoch(epoch)
        train(model, train_dloader, criterion, optimizer)

    if local_rank == 0:
        print("begin testing")
    test(model, test_dloader)

    if local_rank == 0:
        torch.save({"model": model.state_dict()}, "ddp_cpu_checkpoint.pt")

    dist.destroy_process_group()


if __name__ == "__main__":
    args = prepare()
    time_start = time.time()
    main(args)
    time_elapsed = time.time() - time_start

    if int(os.environ["LOCAL_RANK"]) == 0:
        print(f"\ntime elapsed: {time_elapsed:.2f} seconds")
