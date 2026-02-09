"""
Seed the database with the 'Golden Set' of famous AI research papers.
These form the foundation of the genealogy map across multiple research domains.

Domains covered:
- LLM (Language Models)
- CV (Computer Vision)  
- VLM (Vision-Language Models)
- Audio (Speech/Audio Processing)
"""
import asyncio
from app.core import get_vector_store
from app.models import Paper, PaperDNA, NodeType


# =============================================================================
# LLM DOMAIN: Large Language Models (existing + enhanced)
# =============================================================================
LLM_PAPERS = [
    {
        "id": "attention_2017",
        "title": "Attention Is All You Need",
        "year": 2017,
        "authors": ["Vaswani", "Shazeer", "Parmar", "Uszkoreit", "Jones", "Gomez", "Kaiser", "Polosukhin"],
        "domain": "LLM",
        "sub_domain": "Architecture",
        "problem_cluster": "Architecture",
        "topic_weights": {"attention": 1.0, "transformers": 1.0, "sequence_modeling": 0.8, "nlp": 0.7},
        "dna": {
            "villain": "RNNs process sequences sequentially, preventing parallelization and suffering from vanishing gradients on long sequences",
            "hero": "The Transformer architecture using multi-head self-attention to process all positions in parallel",
            "outcome": "BLEU 41.0 on EN-DE translation, fully parallelizable training, foundation for all modern LLMs",
            "key_concepts": ["Self-Attention", "Multi-Head Attention", "Positional Encoding", "Transformer"]
        },
        "abstract": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.",
        "url": "https://arxiv.org/abs/1706.03762"
    },
    {
        "id": "bert_2018",
        "title": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        "year": 2018,
        "authors": ["Devlin", "Chang", "Lee", "Toutanova"],
        "domain": "LLM",
        "sub_domain": "Architecture",
        "problem_cluster": "Architecture",
        "topic_weights": {"transformers": 0.9, "pretraining": 1.0, "nlp": 1.0, "attention": 0.7},
        "dna": {
            "villain": "Unidirectional language models limit the representations and prevent deep bidirectional pre-training",
            "hero": "Masked Language Modeling (MLM) and Next Sentence Prediction (NSP) for bidirectional pre-training",
            "outcome": "SOTA on 11 NLP tasks, including GLUE 80.5%, SQuAD 93.2 F1",
            "key_concepts": ["Masked Language Model", "Bidirectional Encoder", "Pre-training", "Fine-tuning"]
        },
        "abstract": "We introduce a new language representation model called BERT, which stands for Bidirectional Encoder Representations from Transformers. BERT is designed to pre-train deep bidirectional representations from unlabeled text by jointly conditioning on both left and right context.",
        "url": "https://arxiv.org/abs/1810.04805"
    },
    {
        "id": "gpt2_2019",
        "title": "Language Models are Unsupervised Multitask Learners",
        "year": 2019,
        "authors": ["Radford", "Wu", "Child", "Luan", "Amodei", "Sutskever"],
        "domain": "LLM",
        "sub_domain": "Architecture",
        "problem_cluster": "Architecture",
        "topic_weights": {"transformers": 0.9, "language_model": 1.0, "generation": 0.8, "scaling": 0.7},
        "dna": {
            "villain": "NLP systems require task-specific architectures and labeled datasets for each task",
            "hero": "Scaling up language models trained on diverse web text enables zero-shot task transfer",
            "outcome": "Zero-shot SOTA on multiple benchmarks, 1.5B parameters, demonstrated emergent capabilities",
            "key_concepts": ["Zero-Shot Learning", "Autoregressive LM", "WebText Dataset", "Scaling Laws"]
        },
        "abstract": "GPT-2 is a large transformer-based language model with 1.5 billion parameters, trained on a dataset of 8 million web pages. GPT-2 is trained with a simple objective: predict the next word, given all of the previous words within some text.",
        "url": "https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf"
    },
    {
        "id": "gpt3_2020",
        "title": "Language Models are Few-Shot Learners",
        "year": 2020,
        "authors": ["Brown", "Mann", "Ryder", "Subbiah", "Kaplan"],
        "domain": "LLM",
        "sub_domain": "Architecture",
        "problem_cluster": "Architecture",
        "topic_weights": {"transformers": 0.9, "language_model": 1.0, "few_shot": 1.0, "scaling": 1.0, "prompting": 0.9},
        "dna": {
            "villain": "Fine-tuning requires large labeled datasets for each new task",
            "hero": "In-context learning: providing examples in the prompt enables few-shot task performance",
            "outcome": "175B parameters, near-human few-shot performance, defined the 'prompting' paradigm",
            "key_concepts": ["In-Context Learning", "Few-Shot Prompting", "Scaling Laws", "Emergent Abilities"]
        },
        "abstract": "We train GPT-3, an autoregressive language model with 175 billion parameters, and show that scaling up language models greatly improves task-agnostic, few-shot performance, sometimes even reaching competitiveness with prior state-of-the-art fine-tuning approaches.",
        "url": "https://arxiv.org/abs/2005.14165"
    },
    {
        "id": "lora_2021",
        "title": "LoRA: Low-Rank Adaptation of Large Language Models",
        "year": 2021,
        "authors": ["Hu", "Shen", "Wallis", "Allen-Zhu", "Li", "Wang", "Wang", "Chen"],
        "domain": "LLM",
        "sub_domain": "Training",
        "problem_cluster": "Training",
        "topic_weights": {"finetuning": 1.0, "efficiency": 0.9, "llm": 0.8, "adaptation": 1.0},
        "dna": {
            "villain": "Full fine-tuning of large models is prohibitively expensive in compute and storage",
            "hero": "Freeze pretrained weights and inject trainable low-rank matrices into each layer",
            "outcome": "10000x fewer trainable parameters, comparable performance to full fine-tuning, enables personal LLMs",
            "key_concepts": ["Low-Rank Adaptation", "Parameter-Efficient Fine-Tuning", "Adapter Layers"]
        },
        "abstract": "We propose Low-Rank Adaptation, or LoRA, which freezes the pre-trained model weights and injects trainable rank decomposition matrices into each layer of the Transformer architecture, greatly reducing the number of trainable parameters for downstream tasks.",
        "url": "https://arxiv.org/abs/2106.09685"
    },
    {
        "id": "flash_attn_2022",
        "title": "FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness",
        "year": 2022,
        "authors": ["Dao", "Fu", "Ermon", "Rudra", "Ré"],
        "domain": "LLM",
        "sub_domain": "Optimization",
        "problem_cluster": "Optimization",
        "topic_weights": {"attention": 1.0, "efficiency": 1.0, "gpu": 0.9, "memory": 0.9},
        "dna": {
            "villain": "Standard attention is memory-bound due to reading/writing the N×N attention matrix to HBM",
            "hero": "Tiling and recomputation to reduce HBM access, computing attention in blocks",
            "outcome": "2-4x faster training, 5-20x memory reduction, enables longer context lengths",
            "key_concepts": ["IO-Awareness", "Tiling", "Kernel Fusion", "Memory Hierarchy"]
        },
        "abstract": "We propose FlashAttention, an IO-aware exact attention algorithm. FlashAttention uses tiling to reduce the number of memory reads/writes between GPU high bandwidth memory (HBM) and GPU on-chip SRAM.",
        "url": "https://arxiv.org/abs/2205.14135"
    },
    {
        "id": "cot_2022",
        "title": "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models",
        "year": 2022,
        "authors": ["Wei", "Wang", "Schuurmans", "Bosma", "Chi", "Le", "Zhou"],
        "domain": "LLM",
        "sub_domain": "Prompting",
        "problem_cluster": "Training",
        "topic_weights": {"prompting": 1.0, "reasoning": 1.0, "llm": 0.9, "few_shot": 0.7},
        "dna": {
            "villain": "Large language models struggle with multi-step reasoning problems",
            "hero": "Include step-by-step reasoning examples in the prompt to elicit similar reasoning",
            "outcome": "SOTA on math word problems (GSM8K), symbolic reasoning, commonsense reasoning",
            "key_concepts": ["Chain-of-Thought", "Reasoning", "Prompting", "Emergent Abilities"]
        },
        "abstract": "We explore how generating a chain of thought -- a series of intermediate reasoning steps -- significantly improves the ability of large language models to perform complex reasoning.",
        "url": "https://arxiv.org/abs/2201.11903"
    },
    {
        "id": "llama_2023",
        "title": "LLaMA: Open and Efficient Foundation Language Models",
        "year": 2023,
        "authors": ["Touvron", "Lavril", "Izacard", "Martinet", "Lachaux"],
        "domain": "LLM",
        "sub_domain": "Architecture",
        "problem_cluster": "Architecture",
        "topic_weights": {"llm": 1.0, "open_source": 1.0, "transformers": 0.8, "scaling": 0.7},
        "dna": {
            "villain": "Best LLMs are closed-source and inaccessible to the research community",
            "hero": "Open-weight foundation models trained on public data with efficient training",
            "outcome": "LLaMA-13B outperforms GPT-3 (175B), democratized LLM research, spawned ecosystem",
            "key_concepts": ["Open Weights", "RMSNorm", "SwiGLU", "RoPE"]
        },
        "abstract": "We introduce LLaMA, a collection of foundation language models ranging from 7B to 65B parameters. We train our models on trillions of tokens, and show that it is possible to train state-of-the-art models using publicly available datasets exclusively.",
        "url": "https://arxiv.org/abs/2302.13971"
    },
    {
        "id": "rlhf_2022",
        "title": "Training language models to follow instructions with human feedback",
        "year": 2022,
        "authors": ["Ouyang", "Wu", "Jiang", "Almeida", "Wainwright"],
        "domain": "LLM",
        "sub_domain": "Alignment",
        "problem_cluster": "Alignment",
        "topic_weights": {"alignment": 1.0, "rlhf": 1.0, "llm": 0.9, "reward_model": 0.8},
        "dna": {
            "villain": "Language models generate outputs that are misaligned with user intent",
            "hero": "Reinforcement Learning from Human Feedback (RLHF) to align models with human preferences",
            "outcome": "InstructGPT preferred to GPT-3 despite 100x fewer parameters, reduced harmful outputs",
            "key_concepts": ["RLHF", "Reward Model", "PPO", "Human Preference Alignment"]
        },
        "abstract": "We train language models to follow instructions by fine-tuning with human feedback. Our resulting models, called InstructGPT, are much better at following instructions than GPT-3.",
        "url": "https://arxiv.org/abs/2203.02155"
    },
    {
        "id": "constitutional_ai_2022",
        "title": "Constitutional AI: Harmlessness from AI Feedback",
        "year": 2022,
        "authors": ["Bai", "Kadavath", "Kundu", "Askell", "Kernion"],
        "domain": "LLM",
        "sub_domain": "Alignment",
        "problem_cluster": "Alignment",
        "topic_weights": {"alignment": 1.0, "safety": 1.0, "llm": 0.8, "self_improvement": 0.7},
        "dna": {
            "villain": "RLHF requires expensive human feedback and may not scale to complex values",
            "hero": "Self-critique using a 'constitution' of principles to generate AI feedback",
            "outcome": "Models that are helpful, harmless, and honest without explicit human rating each output",
            "key_concepts": ["Constitutional AI", "RLAIF", "Self-Critique", "AI Safety"]
        },
        "abstract": "We develop a method for training harmless AI assistants without human feedback labels. The core idea is for models to generate self-critiques and revisions by consulting a set of principles.",
        "url": "https://arxiv.org/abs/2212.08073"
    },
]


# =============================================================================
# COMPUTER VISION DOMAIN
# =============================================================================
CV_PAPERS = [
    {
        "id": "alexnet_2012",
        "title": "ImageNet Classification with Deep Convolutional Neural Networks",
        "year": 2012,
        "authors": ["Krizhevsky", "Sutskever", "Hinton"],
        "domain": "CV",
        "sub_domain": "Classification",
        "problem_cluster": "Architecture",
        "topic_weights": {"cnn": 1.0, "classification": 1.0, "deep_learning": 1.0, "gpu": 0.7},
        "dna": {
            "villain": "Traditional hand-crafted features fail to scale for large-scale image classification",
            "hero": "Deep CNN with ReLU, dropout, data augmentation, trained on GPUs",
            "outcome": "Won ImageNet 2012 with 15.3% top-5 error (10% better than runner-up), launched deep learning revolution",
            "key_concepts": ["CNN", "ReLU", "Dropout", "GPU Training", "ImageNet"]
        },
        "abstract": "We trained a large, deep convolutional neural network to classify the 1.2 million high-resolution images in the ImageNet LSVRC-2010 contest into the 1000 different classes.",
        "url": "https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html"
    },
    {
        "id": "vgg_2014",
        "title": "Very Deep Convolutional Networks for Large-Scale Image Recognition",
        "year": 2014,
        "authors": ["Simonyan", "Zisserman"],
        "domain": "CV",
        "sub_domain": "Classification",
        "problem_cluster": "Architecture",
        "topic_weights": {"cnn": 1.0, "classification": 0.9, "depth": 0.9},
        "dna": {
            "villain": "Shallow networks have limited representational capacity",
            "hero": "Very deep networks (16-19 layers) with small 3x3 convolutions",
            "outcome": "7.3% top-5 error on ImageNet, showed depth improves performance, widely used for transfer learning",
            "key_concepts": ["Deep Networks", "3x3 Convolutions", "VGG16", "VGG19"]
        },
        "abstract": "In this work we investigate the effect of the convolutional network depth on its accuracy in the large-scale image recognition setting.",
        "url": "https://arxiv.org/abs/1409.1556"
    },
    {
        "id": "resnet_2015",
        "title": "Deep Residual Learning for Image Recognition",
        "year": 2015,
        "authors": ["He", "Zhang", "Ren", "Sun"],
        "domain": "CV",
        "sub_domain": "Classification",
        "problem_cluster": "Architecture",
        "topic_weights": {"cnn": 1.0, "classification": 0.9, "skip_connections": 1.0, "depth": 0.9},
        "dna": {
            "villain": "Very deep networks suffer from degradation - accuracy saturates then degrades rapidly",
            "hero": "Skip connections that learn residual functions, enabling 100+ layer networks",
            "outcome": "Won ImageNet 2015 with 3.57% error, 152 layers, revolutionized deep network training",
            "key_concepts": ["Residual Learning", "Skip Connections", "Batch Normalization", "Deep Networks"]
        },
        "abstract": "We present a residual learning framework to ease the training of networks that are substantially deeper than those used previously. We explicitly reformulate the layers as learning residual functions with reference to the layer inputs.",
        "url": "https://arxiv.org/abs/1512.03385"
    },
    {
        "id": "faster_rcnn_2015",
        "title": "Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks",
        "year": 2015,
        "authors": ["Ren", "He", "Girshick", "Sun"],
        "domain": "CV",
        "sub_domain": "Detection",
        "problem_cluster": "Architecture",
        "topic_weights": {"detection": 1.0, "cnn": 0.9, "region_proposal": 1.0},
        "dna": {
            "villain": "Region proposal methods are a computational bottleneck in object detection",
            "hero": "Region Proposal Network (RPN) shares features with detector for end-to-end training",
            "outcome": "5 fps detection, 73.2% mAP on VOC 2007, became standard two-stage detector",
            "key_concepts": ["RPN", "Two-Stage Detection", "Anchor Boxes", "End-to-End Training"]
        },
        "abstract": "We introduce a Region Proposal Network (RPN) that shares full-image convolutional features with the detection network, thus enabling nearly cost-free region proposals.",
        "url": "https://arxiv.org/abs/1506.01497"
    },
    {
        "id": "unet_2015",
        "title": "U-Net: Convolutional Networks for Biomedical Image Segmentation",
        "year": 2015,
        "authors": ["Ronneberger", "Fischer", "Brox"],
        "domain": "CV",
        "sub_domain": "Segmentation",
        "problem_cluster": "Architecture",
        "topic_weights": {"segmentation": 1.0, "cnn": 0.9, "medical_imaging": 0.8, "encoder_decoder": 0.9},
        "dna": {
            "villain": "Biomedical image segmentation requires very few training samples and precise localization",
            "hero": "Encoder-decoder with skip connections for precise localization with context",
            "outcome": "SOTA on multiple medical segmentation tasks with just ~30 training images",
            "key_concepts": ["Encoder-Decoder", "Skip Connections", "Data Augmentation", "Medical Imaging"]
        },
        "abstract": "We present a network and training strategy that relies on the strong use of data augmentation to use the available annotated samples more efficiently.",
        "url": "https://arxiv.org/abs/1505.04597"
    },
    {
        "id": "yolo_2016",
        "title": "You Only Look Once: Unified, Real-Time Object Detection",
        "year": 2016,
        "authors": ["Redmon", "Divvala", "Girshick", "Farhadi"],
        "domain": "CV",
        "sub_domain": "Detection",
        "problem_cluster": "Architecture",
        "topic_weights": {"detection": 1.0, "realtime": 1.0, "cnn": 0.8},
        "dna": {
            "villain": "Two-stage detectors are slow due to complex pipelines",
            "hero": "Single-shot detection: frame detection as regression, process whole image at once",
            "outcome": "45 fps detection, 63.4% mAP on VOC, enabled real-time applications",
            "key_concepts": ["Single-Shot Detection", "Grid-Based", "Real-Time", "Unified Architecture"]
        },
        "abstract": "We frame object detection as a regression problem to spatially separated bounding boxes and associated class probabilities. A single neural network predicts bounding boxes and class probabilities directly from full images in one evaluation.",
        "url": "https://arxiv.org/abs/1506.02640"
    },
    {
        "id": "mask_rcnn_2017",
        "title": "Mask R-CNN",
        "year": 2017,
        "authors": ["He", "Gkioxari", "Dollar", "Girshick"],
        "domain": "CV",
        "sub_domain": "Segmentation",
        "problem_cluster": "Architecture",
        "topic_weights": {"segmentation": 1.0, "detection": 0.9, "instance_segmentation": 1.0},
        "dna": {
            "villain": "Instance segmentation requires both detection and pixel-level segmentation",
            "hero": "Add mask prediction branch parallel to bbox regression, with RoIAlign for better alignment",
            "outcome": "37.1% mask AP on COCO, unified framework for detection + segmentation",
            "key_concepts": ["Instance Segmentation", "RoIAlign", "Multi-Task Learning", "Mask Branch"]
        },
        "abstract": "We present Mask R-CNN, which extends Faster R-CNN by adding a branch for predicting segmentation masks on each Region of Interest (RoI), in parallel with the existing branch for classification and bounding box regression.",
        "url": "https://arxiv.org/abs/1703.06870"
    },
    {
        "id": "vit_2020",
        "title": "An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale",
        "year": 2020,
        "authors": ["Dosovitskiy", "Beyer", "Kolesnikov", "Weissenborn", "Houlsby"],
        "domain": "CV",
        "sub_domain": "Classification",
        "problem_cluster": "Architecture",
        "topic_weights": {"transformers": 1.0, "attention": 1.0, "classification": 0.9, "vision": 1.0},
        "dna": {
            "villain": "CNNs dominate vision but self-attention has computational advantages from NLP",
            "hero": "Pure Transformer on image patches - no convolutions, achieves SOTA with enough data",
            "outcome": "88.55% ImageNet accuracy, demonstrated Transformers transfer to vision",
            "key_concepts": ["Vision Transformer", "Patch Embeddings", "Attention in Vision", "Large-Scale Pretraining"]
        },
        "abstract": "We show that a pure transformer applied directly to sequences of image patches can perform very well on image classification tasks.",
        "url": "https://arxiv.org/abs/2010.11929"
    },
    {
        "id": "swin_2021",
        "title": "Swin Transformer: Hierarchical Vision Transformer using Shifted Windows",
        "year": 2021,
        "authors": ["Liu", "Lin", "Cao", "Hu", "Wei", "Zhang", "Gould"],
        "domain": "CV",
        "sub_domain": "Classification",
        "problem_cluster": "Architecture",
        "topic_weights": {"transformers": 1.0, "attention": 0.9, "hierarchical": 0.9, "vision": 1.0},
        "dna": {
            "villain": "ViT has quadratic complexity with image size, not suitable for dense prediction",
            "hero": "Hierarchical representation with shifted windows for linear complexity",
            "outcome": "87.3% ImageNet, SOTA on COCO detection (58.7 box AP), versatile backbone",
            "key_concepts": ["Shifted Windows", "Hierarchical Features", "Local Attention", "Linear Complexity"]
        },
        "abstract": "We present a new vision Transformer that produces a hierarchical representation and has linear computational complexity with respect to image size.",
        "url": "https://arxiv.org/abs/2103.14030"
    },
    {
        "id": "stable_diffusion_2022",
        "title": "High-Resolution Image Synthesis with Latent Diffusion Models",
        "year": 2022,
        "authors": ["Rombach", "Blattmann", "Lorenz", "Esser", "Ommer"],
        "domain": "CV",
        "sub_domain": "Generation",
        "problem_cluster": "Architecture",
        "topic_weights": {"diffusion": 1.0, "generation": 1.0, "latent_space": 0.9, "text_to_image": 0.8},
        "dna": {
            "villain": "Diffusion models are computationally expensive in pixel space",
            "hero": "Apply diffusion in latent space of pretrained autoencoder for efficiency",
            "outcome": "High-quality 512x512 images, 10x faster than pixel-space diffusion, enabled Stable Diffusion",
            "key_concepts": ["Latent Diffusion", "Autoencoder", "Cross-Attention Conditioning", "Classifier-Free Guidance"]
        },
        "abstract": "We propose latent diffusion models which achieve state-of-the-art synthesis results while enabling efficient training and inference on limited computational resources.",
        "url": "https://arxiv.org/abs/2112.10752"
    },
]


# =============================================================================
# VISION-LANGUAGE MODELS DOMAIN
# =============================================================================
VLM_PAPERS = [
    {
        "id": "clip_2021",
        "title": "Learning Transferable Visual Models From Natural Language Supervision",
        "year": 2021,
        "authors": ["Radford", "Kim", "Hallacy", "Ramesh", "Goh", "Agarwal"],
        "domain": "VLM",
        "sub_domain": "Pretraining",
        "problem_cluster": "Architecture",
        "topic_weights": {"contrastive": 1.0, "vision": 1.0, "language": 1.0, "zero_shot": 0.9},
        "dna": {
            "villain": "Vision models require labeled data and don't generalize well to new visual concepts",
            "hero": "Contrastive pretraining on 400M image-text pairs for zero-shot transfer",
            "outcome": "76.2% ImageNet zero-shot, performs well across 30+ datasets without finetuning",
            "key_concepts": ["Contrastive Learning", "Image-Text Pairs", "Zero-Shot Transfer", "Visual Concepts from Language"]
        },
        "abstract": "We demonstrate that the simple pre-training task of predicting which caption goes with which image is an efficient way to learn state-of-the-art image representations from scratch.",
        "url": "https://arxiv.org/abs/2103.00020"
    },
    {
        "id": "dalle_2021",
        "title": "Zero-Shot Text-to-Image Generation",
        "year": 2021,
        "authors": ["Ramesh", "Pavlov", "Goh", "Gray", "Voss", "Radford"],
        "domain": "VLM",
        "sub_domain": "Generation",
        "problem_cluster": "Architecture",
        "topic_weights": {"generation": 1.0, "text_to_image": 1.0, "transformers": 0.8, "vision": 0.9, "language": 0.9},
        "dna": {
            "villain": "Text-to-image generation requires expensive task-specific training",
            "hero": "Autoregressive transformer trained on text-image pairs as single sequence",
            "outcome": "Generates coherent images from complex text descriptions, zero-shot capabilities",
            "key_concepts": ["Autoregressive Generation", "dVAE", "Text-to-Image", "Zero-Shot Generation"]
        },
        "abstract": "We present DALL-E, a transformer language model that generates images from text descriptions using a dataset of text-image pairs.",
        "url": "https://arxiv.org/abs/2102.12092"
    },
    {
        "id": "flamingo_2022",
        "title": "Flamingo: a Visual Language Model for Few-Shot Learning",
        "year": 2022,
        "authors": ["Alayrac", "Donahue", "Luc", "Miech", "Barr", "Hasson"],
        "domain": "VLM",
        "sub_domain": "Few-Shot",
        "problem_cluster": "Architecture",
        "topic_weights": {"few_shot": 1.0, "vision": 1.0, "language": 1.0, "multimodal": 0.9},
        "dna": {
            "villain": "VL models require task-specific finetuning and can't handle interleaved image-text",
            "hero": "Perceiver-based visual encoder + gated cross-attention for few-shot multimodal learning",
            "outcome": "SOTA few-shot on 16 multimodal benchmarks, handles interleaved image/video and text",
            "key_concepts": ["Perceiver Resampler", "Gated Cross-Attention", "Few-Shot VLM", "Interleaved Modalities"]
        },
        "abstract": "We present Flamingo, a family of Visual Language Models (VLMs) with few-shot learning capabilities.",
        "url": "https://arxiv.org/abs/2204.14198"
    },
    {
        "id": "blip_2022",
        "title": "BLIP: Bootstrapping Language-Image Pre-training for Unified Vision-Language Understanding and Generation",
        "year": 2022,
        "authors": ["Li", "Li", "Xiong", "Hoi"],
        "domain": "VLM",
        "sub_domain": "Pretraining",
        "problem_cluster": "Architecture",
        "topic_weights": {"pretraining": 1.0, "vision": 1.0, "language": 1.0, "captioning": 0.8, "vqa": 0.8},
        "dna": {
            "villain": "Vision-language pretraining uses noisy web data and fixed objectives",
            "hero": "Bootstrapped dataset cleaning + multimodal encoder-decoder for unified VL tasks",
            "outcome": "SOTA on image captioning, VQA, and image-text retrieval with cleaner pretraining",
            "key_concepts": ["Captioning Filter", "Multimodal Encoder-Decoder", "Unified VL", "Web Data Bootstrapping"]
        },
        "abstract": "We propose BLIP, a new VLP framework which transfers flexibly to both vision-language understanding and generation tasks.",
        "url": "https://arxiv.org/abs/2201.12086"
    },
    {
        "id": "llava_2023",
        "title": "Visual Instruction Tuning",
        "year": 2023,
        "authors": ["Liu", "Li", "Wu", "Lee"],
        "domain": "VLM",
        "sub_domain": "Instruction-Following",
        "problem_cluster": "Architecture",
        "topic_weights": {"instruction_tuning": 1.0, "vision": 1.0, "llm": 1.0, "multimodal": 1.0},
        "dna": {
            "villain": "Existing VLMs don't follow complex visual instructions like GPT-4",
            "hero": "Connect CLIP vision encoder to LLaMA with visual instruction tuning data",
            "outcome": "First open-source GPT-4V competitor, 85.1% on Science QA",
            "key_concepts": ["Visual Instruction Tuning", "LLM-Vision Integration", "GPT-4 Generated Data", "Multimodal Chat"]
        },
        "abstract": "We present Visual Instruction Tuning, an approach to train large multimodal models that can follow visual instructions.",
        "url": "https://arxiv.org/abs/2304.08485"
    },
    {
        "id": "gpt4v_2023",
        "title": "GPT-4V(ision) System Card",
        "year": 2023,
        "authors": ["OpenAI"],
        "domain": "VLM",
        "sub_domain": "Multimodal",
        "problem_cluster": "Architecture",
        "topic_weights": {"multimodal": 1.0, "vision": 1.0, "llm": 1.0, "instruction_following": 0.9},
        "dna": {
            "villain": "Previous models had limited visual understanding and reasoning",
            "hero": "Natively multimodal GPT-4 with advanced visual understanding",
            "outcome": "Near-human performance on many visual tasks, exceptional reasoning about images",
            "key_concepts": ["Native Multimodal", "Visual Reasoning", "Safe Deployment", "Document Understanding"]
        },
        "abstract": "GPT-4 with vision (GPT-4V) enables users to instruct GPT-4 to analyze image inputs provided by the user.",
        "url": "https://openai.com/research/gpt-4v-system-card"
    },
    {
        "id": "gemini_2024",
        "title": "Gemini: A Family of Highly Capable Multimodal Models",
        "year": 2024,
        "authors": ["Gemini Team", "Google"],
        "domain": "VLM",
        "sub_domain": "Multimodal",
        "problem_cluster": "Architecture",
        "topic_weights": {"multimodal": 1.0, "vision": 1.0, "language": 1.0, "audio": 0.8, "video": 0.9},
        "dna": {
            "villain": "Separate models for different modalities limits unified understanding",
            "hero": "Natively multimodal training across text, images, audio, video from the start",
            "outcome": "SOTA on 30/32 academic benchmarks, first model to outperform humans on MMLU",
            "key_concepts": ["Native Multimodal", "Long Context", "Interleaved Modalities", "Reasoning"]
        },
        "abstract": "We report on a family of multimodal models named Gemini that demonstrate remarkable capabilities across image, audio, video, and text understanding.",
        "url": "https://arxiv.org/abs/2312.11805"
    },
]


# =============================================================================
# AUDIO/SPEECH DOMAIN
# =============================================================================
AUDIO_PAPERS = [
    {
        "id": "deepspeech_2014",
        "title": "Deep Speech: Scaling up end-to-end speech recognition",
        "year": 2014,
        "authors": ["Hannun", "Case", "Casper", "Catanzaro", "Diamos"],
        "domain": "Audio",
        "sub_domain": "Recognition",
        "problem_cluster": "Architecture",
        "topic_weights": {"speech": 1.0, "asr": 1.0, "rnn": 0.9, "ctc": 0.9},
        "dna": {
            "villain": "Traditional ASR requires complex handcrafted pipelines with many components",
            "hero": "End-to-end RNN trained with CTC loss on raw spectrograms",
            "outcome": "16% relative WER improvement on Switchboard, simpler pipeline",
            "key_concepts": ["End-to-End ASR", "CTC Loss", "Bidirectional RNN", "Spectrogram Input"]
        },
        "abstract": "We present a speech recognition system that is significantly simpler than previous approaches, trained end-to-end using Deep Learning.",
        "url": "https://arxiv.org/abs/1412.5567"
    },
    {
        "id": "tacotron_2017",
        "title": "Tacotron: Towards End-to-End Speech Synthesis",
        "year": 2017,
        "authors": ["Wang", "Skerry-Ryan", "Stanton", "Wu", "Weiss"],
        "domain": "Audio",
        "sub_domain": "Synthesis",
        "problem_cluster": "Architecture",
        "topic_weights": {"tts": 1.0, "speech": 1.0, "seq2seq": 0.9, "attention": 0.8},
        "dna": {
            "villain": "Traditional TTS requires separate linguistic, acoustic, and vocoder components",
            "hero": "Sequence-to-sequence with attention from characters to spectrogram",
            "outcome": "3.82 MOS (approaching human at 4.58), first end-to-end TTS",
            "key_concepts": ["End-to-End TTS", "Attention-Based", "Character Input", "Spectrogram Output"]
        },
        "abstract": "We present Tacotron, an end-to-end generative text-to-speech model that synthesizes speech directly from characters.",
        "url": "https://arxiv.org/abs/1703.10135"
    },
    {
        "id": "wavenet_2016",
        "title": "WaveNet: A Generative Model for Raw Audio",
        "year": 2016,
        "authors": ["van den Oord", "Dieleman", "Zen", "Simonyan", "Vinyals"],
        "domain": "Audio",
        "sub_domain": "Synthesis",
        "problem_cluster": "Architecture",
        "topic_weights": {"audio": 1.0, "generation": 1.0, "autoregressive": 0.9, "dilated_conv": 0.9},
        "dna": {
            "villain": "Parametric TTS produces robotic-sounding speech, concatenative TTS lacks flexibility",
            "hero": "Autoregressive dilated convolutions for raw audio generation",
            "outcome": "Naturalness improvement compared to best parametric and concatenative systems",
            "key_concepts": ["Dilated Convolutions", "Autoregressive", "Raw Audio", "High Fidelity"]
        },
        "abstract": "We present WaveNet, a deep generative model of raw audio waveforms. We show it can generate speech which mimics any human voice.",
        "url": "https://arxiv.org/abs/1609.03499"
    },
    {
        "id": "wav2vec2_2020",
        "title": "wav2vec 2.0: A Framework for Self-Supervised Learning of Speech Representations",
        "year": 2020,
        "authors": ["Baevski", "Zhou", "Mohamed", "Auli"],
        "domain": "Audio",
        "sub_domain": "Pretraining",
        "problem_cluster": "Architecture",
        "topic_weights": {"speech": 1.0, "self_supervised": 1.0, "contrastive": 0.9, "pretraining": 0.9},
        "dna": {
            "villain": "Speech recognition requires large amounts of labeled transcribed audio",
            "hero": "Self-supervised pretraining with contrastive learning on unlabeled audio",
            "outcome": "WER 1.8% on Librispeech with only 10 minutes of labeled data",
            "key_concepts": ["Self-Supervised Speech", "Contrastive Learning", "Quantized Representations", "Low-Resource ASR"]
        },
        "abstract": "We show for the first time that learning powerful representations from speech audio alone followed by fine-tuning on transcribed speech can outperform the best semi-supervised methods.",
        "url": "https://arxiv.org/abs/2006.11477"
    },
    {
        "id": "whisper_2022",
        "title": "Robust Speech Recognition via Large-Scale Weak Supervision",
        "year": 2022,
        "authors": ["Radford", "Kim", "Xu", "Brockman", "McLeavey", "Sutskever"],
        "domain": "Audio",
        "sub_domain": "Recognition",
        "problem_cluster": "Architecture",
        "topic_weights": {"speech": 1.0, "asr": 1.0, "multilingual": 0.9, "robustness": 1.0},
        "dna": {
            "villain": "ASR models trained on clean data fail on diverse real-world audio",
            "hero": "Train on 680K hours of diverse weakly-labeled multilingual audio from web",
            "outcome": "Near-human robustness, works across languages/accents without finetuning",
            "key_concepts": ["Weak Supervision", "Multilingual ASR", "Robustness", "Zero-Shot Transfer"]
        },
        "abstract": "We study the capabilities of speech processing systems trained simply to predict large amounts of transcripts of audio on the internet.",
        "url": "https://arxiv.org/abs/2212.04356"
    },
    {
        "id": "audiolm_2022",
        "title": "AudioLM: a Language Modeling Approach to Audio Generation",
        "year": 2022,
        "authors": ["Borsos", "Marinier", "Vincent", "Kharitonov", "Pietquin"],
        "domain": "Audio",
        "sub_domain": "Generation",
        "problem_cluster": "Architecture",
        "topic_weights": {"audio": 1.0, "generation": 1.0, "language_model": 0.9, "tokenization": 0.8},
        "dna": {
            "villain": "Audio generation requires complex task-specific models",
            "hero": "Treat audio as tokens and apply language modeling for unified generation",
            "outcome": "High-quality speech continuation, maintains speaker identity and prosody",
            "key_concepts": ["Audio Tokenization", "Language Modeling for Audio", "SoundStream", "Hierarchical Tokens"]
        },
        "abstract": "We introduce AudioLM, a framework for audio generation that enables high-quality audio generation with long-term consistency by using a language modeling approach.",
        "url": "https://arxiv.org/abs/2209.03143"
    },
    {
        "id": "musiclm_2023",
        "title": "MusicLM: Generating Music From Text",
        "year": 2023,
        "authors": ["Agostinelli", "Denk", "Borsos", "Engel", "Verzetti"],
        "domain": "Audio",
        "sub_domain": "Generation",
        "problem_cluster": "Architecture",
        "topic_weights": {"audio": 1.0, "music": 1.0, "text_to_audio": 1.0, "generation": 0.9},
        "dna": {
            "villain": "Text-to-music generation lacks long-term structure and audio fidelity",
            "hero": "Hierarchical sequence-to-sequence with MuLan for text conditioning",
            "outcome": "High-fidelity music from text descriptions, 24 kHz output",
            "key_concepts": ["Text-to-Music", "MuLan Embeddings", "Hierarchical Generation", "Long-Form Audio"]
        },
        "abstract": "We introduce MusicLM, a model generating high-fidelity music from text descriptions such as 'a calming violin melody backed by a distorted guitar riff'.",
        "url": "https://arxiv.org/abs/2301.11325"
    },
]


# =============================================================================
# COMBINED GOLDEN SET 
# =============================================================================
GOLDEN_SET = LLM_PAPERS + CV_PAPERS + VLM_PAPERS + AUDIO_PAPERS


# =============================================================================
# EDGES: Within-domain and Cross-domain relationships
# =============================================================================

# LLM internal edges
LLM_EDGES = [
    {"source_id": "attention_2017", "target_id": "bert_2018", "edge_type": "extends", 
     "label": "BERT uses the Transformer encoder architecture"},
    {"source_id": "attention_2017", "target_id": "gpt2_2019", "edge_type": "extends",
     "label": "GPT-2 uses the Transformer decoder architecture"},
    {"source_id": "gpt2_2019", "target_id": "gpt3_2020", "edge_type": "extends",
     "label": "GPT-3 scales up GPT-2 to 175B parameters"},
    {"source_id": "attention_2017", "target_id": "flash_attn_2022", "edge_type": "optimizes",
     "label": "FlashAttention optimizes transformer attention computation"},
    {"source_id": "gpt3_2020", "target_id": "lora_2021", "edge_type": "optimizes",
     "label": "LoRA enables efficient fine-tuning of large models"},
    {"source_id": "gpt3_2020", "target_id": "cot_2022", "edge_type": "extends",
     "label": "Chain-of-Thought leverages in-context learning for reasoning"},
    {"source_id": "gpt3_2020", "target_id": "rlhf_2022", "edge_type": "extends",
     "label": "RLHF aligns GPT-3 to human preferences"},
    {"source_id": "rlhf_2022", "target_id": "constitutional_ai_2022", "edge_type": "extends",
     "label": "Constitutional AI replaces human feedback with AI self-critique"},
    {"source_id": "gpt3_2020", "target_id": "llama_2023", "edge_type": "inspiration",
     "label": "LLaMA creates open-source alternative to GPT-3"},
]

# CV internal edges
CV_EDGES = [
    {"source_id": "alexnet_2012", "target_id": "vgg_2014", "edge_type": "extends",
     "label": "VGG extends AlexNet with deeper 3x3 convolutions"},
    {"source_id": "vgg_2014", "target_id": "resnet_2015", "edge_type": "extends",
     "label": "ResNet adds skip connections for very deep networks"},
    {"source_id": "alexnet_2012", "target_id": "faster_rcnn_2015", "edge_type": "extends",
     "label": "Faster R-CNN uses CNN backbones for object detection"},
    {"source_id": "faster_rcnn_2015", "target_id": "mask_rcnn_2017", "edge_type": "extends",
     "label": "Mask R-CNN adds segmentation branch to Faster R-CNN"},
    {"source_id": "resnet_2015", "target_id": "unet_2015", "edge_type": "concurrent",
     "label": "U-Net and ResNet both use skip connections"},
    {"source_id": "faster_rcnn_2015", "target_id": "yolo_2016", "edge_type": "optimizes",
     "label": "YOLO optimizes detection for real-time speed"},
    {"source_id": "vit_2020", "target_id": "swin_2021", "edge_type": "extends",
     "label": "Swin adds hierarchical structure to Vision Transformer"},
    {"source_id": "swin_2021", "target_id": "stable_diffusion_2022", "edge_type": "extends",
     "label": "Stable Diffusion uses transformer-based UNet"},
]

# VLM internal edges
VLM_EDGES = [
    {"source_id": "clip_2021", "target_id": "dalle_2021", "edge_type": "extends",
     "label": "DALL-E builds on CLIP's image-text understanding"},
    {"source_id": "clip_2021", "target_id": "blip_2022", "edge_type": "extends",
     "label": "BLIP improves on CLIP's contrastive learning"},
    {"source_id": "clip_2021", "target_id": "flamingo_2022", "edge_type": "extends",
     "label": "Flamingo uses CLIP-style vision encoder"},
    {"source_id": "clip_2021", "target_id": "llava_2023", "edge_type": "extends",
     "label": "LLaVA uses CLIP vision encoder with LLaMA"},
    {"source_id": "flamingo_2022", "target_id": "gpt4v_2023", "edge_type": "inspiration",
     "label": "GPT-4V extends few-shot multimodal learning"},
    {"source_id": "gpt4v_2023", "target_id": "gemini_2024", "edge_type": "concurrent",
     "label": "Gemini competes with GPT-4V on multimodal tasks"},
]

# Audio internal edges
AUDIO_EDGES = [
    {"source_id": "deepspeech_2014", "target_id": "wav2vec2_2020", "edge_type": "extends",
     "label": "wav2vec 2.0 adds self-supervised pretraining to ASR"},
    {"source_id": "wav2vec2_2020", "target_id": "whisper_2022", "edge_type": "extends",
     "label": "Whisper scales supervised ASR to 680K hours"},
    {"source_id": "wavenet_2016", "target_id": "tacotron_2017", "edge_type": "concurrent",
     "label": "Both pioneered neural speech synthesis"},
    {"source_id": "wavenet_2016", "target_id": "audiolm_2022", "edge_type": "inspiration",
     "label": "AudioLM uses neural audio tokenization like WaveNet"},
    {"source_id": "audiolm_2022", "target_id": "musiclm_2023", "edge_type": "extends",
     "label": "MusicLM extends AudioLM to text-conditioned music"},
]

# CRITICAL: Cross-domain edges (connecting different research areas)
CROSS_DOMAIN_EDGES = [
    # Transformer → Vision
    {"source_id": "attention_2017", "target_id": "vit_2020", "edge_type": "cross_domain_extends",
     "label": "ViT applies Transformer architecture to image patches"},
    
    # Transformer → Audio  
    {"source_id": "attention_2017", "target_id": "whisper_2022", "edge_type": "cross_domain_extends",
     "label": "Whisper uses Transformer encoder-decoder for speech"},
    
    # GPT → Audio
    {"source_id": "gpt2_2019", "target_id": "audiolm_2022", "edge_type": "cross_domain_extends",
     "label": "AudioLM applies GPT-style language modeling to audio tokens"},
    
    # Vision + Language → VLM
    {"source_id": "vit_2020", "target_id": "clip_2021", "edge_type": "extends",
     "label": "CLIP uses ViT vision encoder for contrastive learning"},
    {"source_id": "bert_2018", "target_id": "clip_2021", "edge_type": "extends",
     "label": "CLIP uses BERT-style text encoder"},
    
    # LLM + Vision → Multimodal
    {"source_id": "llama_2023", "target_id": "llava_2023", "edge_type": "extends",
     "label": "LLaVA fine-tunes LLaMA for visual instruction following"},
    {"source_id": "gpt3_2020", "target_id": "flamingo_2022", "edge_type": "extends",
     "label": "Flamingo integrates frozen LLM with vision"},
    
    # Diffusion + Text
    {"source_id": "clip_2021", "target_id": "stable_diffusion_2022", "edge_type": "extends",
     "label": "Stable Diffusion uses CLIP text encoder for conditioning"},
    {"source_id": "dalle_2021", "target_id": "stable_diffusion_2022", "edge_type": "extends",
     "label": "Stable Diffusion improves on DALL-E with latent diffusion"},
    
    # Multimodal convergence
    {"source_id": "whisper_2022", "target_id": "gemini_2024", "edge_type": "extends",
     "label": "Gemini includes native audio understanding like Whisper"},
    {"source_id": "llava_2023", "target_id": "gemini_2024", "edge_type": "concurrent",
     "label": "Both achieve multimodal instruction following"},
]

# Combine all edges
GOLDEN_EDGES = LLM_EDGES + CV_EDGES + VLM_EDGES + AUDIO_EDGES + CROSS_DOMAIN_EDGES


def seed_golden_set(force: bool = False):
    """
    Seed the vector database with the Golden Set.
    
    Args:
        force: If True, clear existing global papers and reseed with full metadata
    """
    vector_store = get_vector_store()
    
    # If force mode, clear the global collection first
    if force:
        print("🔄 Force mode: Clearing existing global papers...")
        try:
            vector_store.client.delete_collection("global_papers")
            vector_store.global_collection = vector_store.client.get_or_create_collection(
                name="global_papers",
                metadata={"description": "Pre-seeded famous papers"}
            )
            print("✓ Global collection cleared")
        except Exception as e:
            print(f"Note: Could not clear collection: {e}")
    
    for paper_data in GOLDEN_SET:
        # Check if already exists (skip if not forcing)
        if not force and vector_store.paper_exists(paper_data["id"]):
            print(f"Skipping {paper_data['title']} (already exists)")
            continue
        
        # Create Paper object
        dna = PaperDNA(**paper_data["dna"])
        paper = Paper(
            id=paper_data["id"],
            title=paper_data["title"],
            year=paper_data["year"],
            authors=paper_data.get("authors", []),
            problem_cluster=paper_data["problem_cluster"],
            domain=paper_data.get("domain", "LLM"),
            sub_domain=paper_data.get("sub_domain"),
            topic_weights=paper_data.get("topic_weights", {}),
            dna=dna,
            node_type=NodeType.GLOBAL,
            abstract=paper_data.get("abstract", ""),
        )
        
        # Build embedding text
        embedding_text = paper_data.get("abstract", "")
        embedding_text += f"\nProblem: {dna.villain}"
        embedding_text += f"\nMethod: {dna.hero}"
        embedding_text += f"\nOutcome: {dna.outcome}"
        embedding_text += f"\nConcepts: {', '.join(dna.key_concepts)}"
        embedding_text += f"\nDomain: {paper_data.get('domain', 'LLM')}"
        
        # Add to global collection
        vector_store.add_paper(paper, embedding_text, collection="global")
        print(f"Added: [{paper.domain}] {paper.title} ({paper.year})")
    
    print(f"\nSeeded {len(GOLDEN_SET)} papers into the Golden Set:")
    print(f"  - LLM: {len(LLM_PAPERS)}")
    print(f"  - CV: {len(CV_PAPERS)}")
    print(f"  - VLM: {len(VLM_PAPERS)}")
    print(f"  - Audio: {len(AUDIO_PAPERS)}")


def get_golden_edges():
    """Get the foundational edges (for graph router to use on startup)."""
    from app.models import Edge, EdgeType
    
    edges = []
    for e in GOLDEN_EDGES:
        edges.append(Edge(
            source_id=e["source_id"],
            target_id=e["target_id"],
            edge_type=EdgeType(e["edge_type"]),
            label=e["label"]
        ))
    return edges


if __name__ == "__main__":
    import sys
    force = "--force" in sys.argv or "-f" in sys.argv
    if force:
        print("🚀 Running with FORCE mode - will clear and reseed all papers")
    seed_golden_set(force=force)
