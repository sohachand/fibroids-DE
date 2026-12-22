"""Chapters 4-6."""
from docx.enum.text import WD_ALIGN_PARAGRAPH

FIG = "/home/claude/fib/figs/"
ATT = "/mnt/user-data/attachments/453efc91-e36c-53e9-9a7f-3556439baa79/"


def build(R):
    # ══════════════════════════════════ CHAPTER 4
    R.chapter(4, "Implementation, Results and Analysis")
    R.p("This chapter reports what was built and what it produced. It describes the "
        "implementation and the two substantive defects found and corrected during "
        "development, sets out the verification and validation procedure and the checks run "
        "before any model was trained, presents the validation and held-out test results with "
        "their statistical analysis and a diagnosis of the one clear failure, records the "
        "feedback received and the iterations it produced, and assesses the advantages, "
        "limitations and potential applications of the work.")

    R.section_h("4.1", "Implementation")
    R.subsection_h("4.1.1", "Environment and dataset audit")
    R.p("The pipeline is implemented in Python using PyTorch for the models and training "
        "loop, MONAI for the three-dimensional architectures and sliding-window inference, "
        "nibabel and SimpleITK for NIfTI handling and resampling, SciPy for the statistical "
        "tests and pandas for the result tables. Training was carried out on a single NVIDIA "
        "A100 GPU in a hosted notebook session with mixed-precision arithmetic enabled.")
    R.p("The dataset audit was the first step and produced a result worth recording. The UMD "
        "release provides 317 T2-weighted image files, but only 266 of these have a matching "
        "annotation file. The pipeline computes this difference explicitly and excludes the "
        "51 unpaired volumes rather than discovering the mismatch during training. Within the "
        "paired set, image and label array shapes were verified to be equal for every case, "
        "all image intensities were verified to be finite, and the label values were "
        "confirmed to lie in the range 0 to 4 with fibroid corresponding to label 3.")
    R.table("Dataset audit results",
            ["Quantity", "Value", "Note"],
            [["T2-weighted image files released", "317", "As distributed"],
             ["Files with a matching annotation", "266", "Used in this study"],
             ["Files excluded for want of an annotation", "51", "Explicitly excluded"],
             ["Development cases (train + validation)", "212", "All contain fibroid tissue"],
             ["Distinct label values", "5 (0–4)", "Fibroid = label 3"],
             ["Fibroid prevalence in the training split", "0.69 %", "Of all voxels"],
             ["Shape agreement between image and label", "212 / 212", "Verified"],
             ["Volumes with non-finite intensities", "0", "Verified"]],
            widths=[2.6, 1.2, 2.1], align_body=[None, "c", None])
    R.subsection_h("4.1.2", "Preprocessing, caching and a performance defect")
    R.p("Native geometry was measured across the 212 development cases before any "
        "preprocessing decision was taken, and the measurements are reported in Table 4.2. "
        "They are the evidence base for the in-plane-only resampling decision of Section "
        "3.3.2.")
    R.table("Native geometry measured across the 212 development cases",
            ["Property", "Range", "Median"],
            [["In-plane voxel spacing", "0.2462 – 0.7812 mm", "0.4839 mm"],
             ["Slice thickness", "4.4 – 7.0 mm", "6.325 mm"],
             ["Slices per volume", "20 – 30", "23"],
             ["Through-plane to in-plane ratio", "—", "≈ 13 : 1"]],
            widths=[2.4, 2.0, 1.5], align_body=[None, "c", "c"])
    R.p("The first implementation of the two-dimensional data loader contained a defect "
        "serious enough to have made the project infeasible, and it is recorded here because "
        "finding it was a substantive part of the work. The loader's item-retrieval method "
        "opened and decompressed the entire three-dimensional volume in order to return a "
        "single two-dimensional slice. Since each volume yields twenty to thirty slices and "
        "each epoch visits every slice, the same compressed volume was being decompressed "
        "twenty to thirty times per epoch, from network-backed storage. The fix was to "
        "introduce a slice cache that decompresses each volume once, stores it as a "
        "memory-mapped array with the image as float16 and the label as uint8, and builds a "
        "flat index from slice position to array offset. Measured against the original loader "
        "on identical data, the cached loader is approximately 105 times faster. This change "
        "is what brought all five training runs within the available compute budget.",
        before=4)
    R.subsection_h("4.1.3", "Models and a correctness defect in the attention gate")
    R.p("The five models were implemented as described in Section 3.3.3. During unit testing "
        "of the attention gate a correctness defect was found. The gate's internal "
        "convolutions had been declared with a bias term and were immediately followed by "
        "batch normalisation. Because batch normalisation subtracts the per-channel mean of "
        "its input, any per-channel constant added by a preceding bias is removed exactly, so "
        "the bias parameters can never receive a gradient and occupy memory while remaining "
        "permanently at their initial values. The defect was detected by a gradient-flow test "
        "that asserts a non-zero gradient on every trainable parameter after one backward "
        "pass, and was corrected by declaring those convolutions without bias. The defect "
        "would not have produced an error message or an obviously wrong result; it would "
        "simply have left part of the model silently inert.")
    R.p("Two further implementation issues arose from library versions and are recorded for "
        "reproducibility. MONAI version 1.6 removed the img_size argument from its SwinUNETR "
        "constructor, which raises a TypeError on any environment installing the current "
        "release; the instantiation is therefore guarded by an inspection of the "
        "constructor's signature. Separately, SwinUNETR requires a spatial patch size of at "
        "least 64 voxels in every dimension, because below that the deepest feature map "
        "collapses to a single spatial element and instance normalisation fails; our initial "
        "unit test used a 32-voxel cube and failed for this reason rather than because of any "
        "fault in the model.")

    R.section_h("4.2", "Testing, validation and verification")
    R.subsection_h("4.2.1", "Validity controls")
    R.p("Three controls protect the validity of the reported results. First, the split is "
        "performed at the level of the patient, never the slice. Adjacent slices from one "
        "patient are nearly identical, so a slice-level split would place near-duplicates of "
        "training data into the validation and test sets and would inflate every reported "
        "score. The pipeline asserts that the three sets are pairwise disjoint and that "
        "their union covers all 266 cases; the assertion is executed before training and "
        "halts the run if it fails. Second, the split is persisted to a file under a fixed "
        "random seed so that every model trains and is evaluated on exactly the same "
        "patients. Third, the 54 held-out test patients were evaluated exactly once, after "
        "all five models were trained and all hyper-parameters frozen; no model and no "
        "setting was altered after that evaluation.")
    R.table("Patient-level split of the 266 paired cases",
            ["Set", "Patients", "Share", "Purpose"],
            [["Training", "172", "64.7 %", "Parameter learning"],
             ["Validation", "40", "15.0 %", "Checkpoint selection and monitoring"],
             ["Held-out test", "54", "20.3 %", "Final evaluation, opened once"]],
            widths=[1.3, 1.1, 1.0, 2.5], align_body=[None, "c", "c", None])
    R.subsection_h("4.2.2", "Pre-training verification")
    R.p("Two gates were run before committing compute to full training. A one-step forward "
        "and backward pass was executed on the GPU for all five models to confirm that "
        "tensor shapes, loss computation and gradient flow were correct end to end; all five "
        "passed. An overfit gate was then run on SwinUNETR, the most complex model: trained "
        "on only four cases for thirty iterations, a correctly wired model must be able to "
        "memorise them and its loss must fall substantially. The loss fell from 1.498 to "
        "0.995, a reduction of 33.6 per cent against a required threshold of 20 per cent. "
        "This established that the model, loss and optimiser were correctly connected before "
        "any conclusion was drawn from its later failure to generalise, which matters because "
        "it allows that failure to be attributed to training dynamics rather than to a wiring "
        "fault.")
    R.table("Training configuration. All factors other than learning rate and batch "
            "construction are identical across the five models.",
            ["Setting", "2D / 2.5D / Attention", "3D U-Net / SwinUNETR"],
            [["Epochs", "30", "30"],
             ["Learning rate", "1 × 10⁻³", "1 × 10⁻⁴"],
             ["Batch construction", "16 slices", "2 patches of 128×128×32"],
             ["Optimiser", "AdamW, weight decay 1 × 10⁻⁵", "AdamW, weight decay 1 × 10⁻⁵"],
             ["Schedule", "Cosine annealing", "Cosine annealing"],
             ["Precision", "Mixed (autocast + gradient scaling)", "Mixed (autocast + gradient scaling)"],
             ["Random seed", "42", "42"],
             ["Checkpoint rule", "Highest validation fibroid Dice", "Highest validation fibroid Dice"]],
            widths=[1.5, 2.2, 2.2], align_body=[None, "c", "c"])
    R.p("The difference in learning rate between the two groups is a confound and is reported "
        "as such. It means that a comparison between a two-dimensional and a "
        "three-dimensional model is not controlled for optimisation setting, and conclusions "
        "drawn across that boundary are correspondingly weaker than conclusions drawn within "
        "a group. Section 4.5 lists this among the limitations and Section 6.2 lists its "
        "correction as required future work.", before=4)

    R.section_h("4.3", "Results and analysis")
    R.subsection_h("4.3.1", "Validation results")
    R.table("Best validation fibroid Dice and the epoch at which it occurred",
            ["Model", "Best validation Dice", "Epoch (of 30)"],
            [["2D U-Net", "0.3116", "19"],
             ["2D Attention U-Net", "0.3422", "30"],
             ["2.5D U-Net", "0.3568", "28"],
             ["3D U-Net", "0.2991", "16"],
             ["3D SwinUNETR", "0.0817", "2"]],
            widths=[2.2, 1.8, 1.5], align_body=[None, "c", "c"])
    R.p("Three features of the validation results guided the subsequent analysis. The 2.5D "
        "U-Net reached the highest validation Dice. The Attention U-Net was still improving "
        "at epoch 30, which indicates that the thirty-epoch budget was a binding constraint "
        "rather than a converged stopping point for that model. SwinUNETR peaked at epoch 2 "
        "and declined for the remaining twenty-eight, which is the failure diagnosed in "
        "Section 4.3.3.", before=4)
    R.subsection_h("4.3.2", "Held-out test results and statistical analysis")
    R.p("Table 4.6 reports the final results on the 54 held-out patients, with every metric "
        "computed per patient in that patient's original voxel grid and then averaged across "
        "patients. The 2.5D U-Net leads on mean Dice, on median Dice and on boundary error, "
        "the last by a margin of 23 mm over the next model.")
    R.table("Held-out test results on 54 patients. Dice, precision and recall are "
            "dimensionless; HD95 and ASSD are in millimetres. Best value in each column is "
            "shown in bold.",
            ["Model", "Dice mean", "Dice SD", "Dice median", "HD95", "ASSD",
             "Precision", "Recall", "Inference (s)"],
            [["2.5D U-Net", "0.387", "0.315", "0.419", "70.2", "26.1", "0.369", "0.574", "0.051"],
             ["2D Attention U-Net", "0.383", "0.305", "0.353", "93.5", "36.4", "0.384", "0.544", "0.038"],
             ["3D U-Net", "0.361", "0.310", "0.378", "83.8", "31.2", "0.414", "0.408", "0.036"],
             ["2D U-Net", "0.339", "0.302", "0.215", "108.3", "43.7", "0.310", "0.597", "0.036"],
             ["3D SwinUNETR", "0.148", "0.212", "0.032", "129.5", "57.9", "0.142", "0.259", "0.403"]],
            widths=[1.35, 0.72, 0.65, 0.78, 0.6, 0.55, 0.72, 0.6, 0.78], size=9.5,
            align_body=[None, "c", "c", "c", "c", "c", "c", "c", "c"])
    R.p("The precision and recall columns describe behaviours that the Dice column alone "
        "conceals. The plain 2D U-Net achieves the highest recall of all five models at 0.597 "
        "together with the lowest precision at 0.310: it locates fibroid tissue but outlines "
        "it too generously, capturing surrounding myometrium. The 3D U-Net is its opposite, "
        "with the highest precision at 0.414 and the lowest recall among the four U-Nets at "
        "0.408: it is conservative, and what it marks is usually correct but it misses more. "
        "These are clinically distinct error modes — over-segmentation inflates a volume "
        "measurement, under-segmentation may omit a lesion entirely — and a single "
        "overlap metric does not distinguish them.", before=4)
    R.p("Figure 4.1 shows the per-patient distribution underlying these means. Every "
        "distribution is wide: for the 2.5D model the central half of patients spans "
        "approximately 0.07 to 0.71 and the whiskers reach from zero to about 0.88.")
    R.figure(ATT + "585c9637-test_dice_boxplot.png",
             "Distribution of per-patient Dice on the held-out test set. Boxes span the 25th "
             "to 75th percentiles, the central line is the median, and points are outliers. "
             "The spread within each model exceeds the difference between models.",
             width=5.4)
    R.p("Because each of the 54 patients is evaluated by all five models, the comparisons are "
        "paired, and a paired non-parametric test is appropriate. We used the Wilcoxon "
        "signed-rank test on the per-patient Dice values; the results are given in Table 4.7.")
    R.table("Paired Wilcoxon signed-rank tests on per-patient Dice, n = 54",
            ["Comparison", "p-value", "Interpretation"],
            [["2.5D U-Net vs 2D U-Net", "0.0013",
              "Significant improvement over the baseline"],
             ["2D Attention U-Net vs 2D U-Net", "0.0020",
              "Significant improvement over the baseline"],
             ["3D U-Net vs 2D U-Net", "0.4997",
              "No significant difference; statistically indistinguishable"],
             ["2.5D U-Net vs 2D Attention U-Net", "0.9049",
              "No significant difference; the two leading models are tied"],
             ["3D SwinUNETR vs 2D U-Net", "< 0.0001",
              "Significantly worse than the baseline"]],
            widths=[2.3, 0.9, 2.7], align_body=[None, "c", None])
    R.p("The tests reduce four apparent differences to two defensible claims. Both mechanisms "
        "for supplying additional context — neighbouring slices in the 2.5D model and "
        "learned attention in the Attention U-Net — improve significantly on the plain "
        "baseline. The two leading models cannot be ranked against each other, since "
        "p = 0.9049 indicates no difference whatsoever; we therefore do not claim that the "
        "2.5D U-Net is better than the Attention U-Net, only that both are better than the "
        "baseline. Full three-dimensional context, as configured here, produced no measurable "
        "improvement at all.", before=4)
    R.subsection_h("4.3.3", "Diagnosis of the SwinUNETR failure")
    R.p("SwinUNETR produced a mean Dice of 0.148, the worst result on every metric, and its "
        "failure requires explanation rather than dismissal. The observed behaviour was that "
        "the training loss fell steadily from 0.895 to 0.213 across the thirty epochs while "
        "validation fibroid Dice collapsed from 0.082 to 0.007, with the best validation "
        "score occurring at epoch 2.")
    R.p("This pattern is not overfitting. Overfitting is the divergence of training and "
        "validation performance measured on the same quantity. Here the two quantities "
        "differ: the loss is averaged across all four tissue classes, whereas the reported "
        "Dice concerns the fibroid class alone. Our hypothesis is therefore that the model "
        "reduced its total loss by improving its predictions on the two large and "
        "comparatively easy classes, the uterine wall and the endometrial cavity, while "
        "abandoning the rarest and hardest class altogether. Such a trajectory lowers the "
        "aggregate loss monotonically while fibroid Dice falls to nothing, which is precisely "
        "what the logs show.")
    R.p("The supporting evidence is the comparison with the 3D U-Net. SwinUNETR holds 15.70 "
        "million parameters and sees 1,376 patches per epoch. The 3D U-Net holds 0.60 "
        "million — a factor of twenty-six smaller — and is trained on exactly the "
        "same loader, the same learning rate, the same patch sampling and the same number of "
        "patches, and it scored 0.361. The data pipeline is therefore not at fault; what "
        "differs is the ratio of model capacity to available data. Transformer architectures "
        "additionally require learning-rate warm-up and schedules considerably longer than "
        "thirty epochs, neither of which this experiment provided. The correct conclusion is "
        "that 0.148 is not a measurement of what SwinUNETR can achieve on this task but of "
        "what an undertrained SwinUNETR achieves; this is stated as a limitation in Section "
        "4.5 rather than presented as evidence against transformers.")
    R.p("Two independent facts support the diagnosis rather than an implementation fault. "
        "The overfit gate of Section 4.2.2 established that the model could reduce its loss "
        "by 33.6 per cent on four cases, so the architecture, loss and optimiser were "
        "correctly connected. And the 2026 medRxiv benchmark [1], evaluating the same "
        "architecture on the same public dataset, likewise ranks Swin-UNETR last of four "
        "architectures at a macro Dice of 0.592 against U-Net's 0.647. Our ordering therefore "
        "reproduces an independently published ordering.")
    R.subsection_h("4.3.4", "Per-patient analysis: the dominant source of variation")
    R.p("The most consequential finding of the project is not which model ranked first but "
        "the scale of the variation between patients relative to the variation between "
        "models. The mean Dice separating our best U-Net from our worst is 0.05. The range "
        "of per-patient Dice within any single model is approximately 0.60. Variation "
        "between patients therefore exceeds variation between architectures by an order of "
        "magnitude.")
    R.table("Per-patient agreement and disagreement across the five models, n = 54",
            ["Quantity", "Count", "Share"],
            [["Patients scoring below 0.1 on all five models", "11", "20.4 %"],
             ["Patients scoring above 0.5 on all five models", "6", "11.1 %"],
             ["Patients on which no model exceeded 0.5", "25", "46.3 %"],
             ["Patients on which the 3D U-Net scored highest", "20", "37.0 %"],
             ["Patients on which the 2.5D U-Net scored highest", "16", "29.6 %"],
             ["Patients on which the Attention U-Net scored highest", "12", "22.2 %"],
             ["Patients on which the 2D U-Net scored highest", "6", "11.1 %"],
             ["Patients on which SwinUNETR scored highest", "0", "0.0 %"]],
            widths=[3.4, 1.0, 1.1], align_body=[None, "c", "c"])
    R.figure(FIG + "fig4_3_patients.png",
             "Left: the number of test patients on which each model achieved the highest "
             "Dice. Right: the distribution of how many of the five models reached Dice "
             "above 0.5 on each patient; 25 patients defeated all five and 6 were handled "
             "by all five.", width=6.0)
    R.p("Two consequences follow. First, a mean Dice near 0.36 should not be read as uniform "
        "mediocrity. It describes a model that performs well on a subset of patients and "
        "fails completely on another subset, and the eleven patients that defeat all five "
        "architectures are properties of those cases rather than of any model. Second, the "
        "ranking by mean conceals a different ranking by frequency: the 3D U-Net ranks third "
        "on mean Dice yet achieves the highest score on twenty of the fifty-four patients, "
        "more than any other model, which is consistent with its high precision and low "
        "recall. Averaging across patients destroys that information entirely.", before=4)
    R.p("This finding is also what makes the lesion-count question raised in mentor review "
        "directly consequential. If the universally failed patients carry several small "
        "fibroids and the models detect only the largest, a per-patient Dice computed over a "
        "merged fibroid class would show exactly this pattern. Testing that explanation is "
        "the first task identified in Section 6.2.")
    R.subsection_h("4.3.5", "Qualitative assessment")
    R.p("Figure 4.3 shows one test slice with the reference annotation and all five "
        "predictions. Four of the five models place their prediction on the correct lesion "
        "at approximately the correct extent. SwinUNETR marks the lesion region but also "
        "several spurious regions elsewhere in the slice, which accounts for its HD95 of "
        "129 mm, since that metric measures distance from predicted boundary to the nearest "
        "true boundary and isolated false-positive regions are far from any true structure.")
    R.figure(ATT + "d42a9f7b-qualitative_comparison.png",
             "Qualitative comparison on patient UMD_221129_007, slice Z = 8. The reference "
             "annotation is shown in green and each model's prediction in red.", width=5.6)
    R.p("The figure also illustrates why qualitative evidence must be presented with its "
        "quantitative counterpart. On this slice the predictions appear satisfactory, but "
        "across the full volume for this same patient the Dice values are 0.014, 0.124, "
        "0.126, 0.207 and 0.023 for the 2D U-Net, Attention U-Net, 2.5D U-Net, 3D U-Net and "
        "SwinUNETR respectively — poor for all five. This is one of the eleven "
        "universally failed patients. A single favourable slice does not evidence a "
        "satisfactory volume, and presenting it alone would have misrepresented the result.",
        before=4)

    R.section_h("4.4", "Feedback received and iterations made")
    R.p("The project's principal iteration followed the mentor review held after the mid-term "
        "presentation. Six points were raised. Table 4.9 records each, the action taken and "
        "where the result appears.")
    R.table("Mentor review points, actions taken and where each is evidenced",
            ["#", "Point raised", "Action taken", "Evidenced in"],
            [["F1", "Establish whether the dataset contains single or multiple fibroids per "
                    "patient",
              "Examined the UMD release and its dataset paper; established that FIGO type is "
              "documented but lesion count is not. Independently corroborated by [4], which "
              "reports the same omission for the same public set.", "2.2.1, 2.3.1, 3.3.5"],
             ["F2", "Add a multiple-fibroid dataset",
              "Searched for a second public annotated fibroid MRI dataset. The two cohorts "
              "that report multiplicity ([3], [4]) are institutional and unreleased; [5] is "
              "unverified. Adopted connected-component recovery of counts from UMD's own "
              "labels as the substitute.", "2.2.1, 3.3.5, 6.2"],
             ["F3", "Review newer papers for comparison",
              "Added five 2025–2026 studies [1]–[6] to the review, including the "
              "medRxiv benchmark on the same dataset, which independently reproduces our "
              "architecture ordering.", "2.2.2, 2.2.3"],
             ["F4", "Confirm the comparison papers involve multiple fibroids",
              "Added an explicit lesion-count column to the comparison table. Only one of "
              "the five published studies reports counts, which is itself reported as gap "
              "G2.", "2.2.3, 2.3.1"],
             ["F5", "Justify the selection of models",
              "Restated the selection as a controlled experiment in which each model "
              "isolates one variable, with the 3D U-Net explicitly configured as a "
              "capacity control, and supported two of the three mechanisms with independent "
              "published measurements ([3] for attention, [2] and [4] for multi-plane "
              "context).", "3.2.3, 3.3.3"],
             ["F6", "Compare results against the papers, and confirm the papers use MR "
                    "images",
              "Confirmed that all five reviewed studies use T2-weighted MRI. Added an "
              "explicit statement of what the comparison does and does not support, since "
              "label definitions and cohort selection differ.", "2.2.3, 4.4.1"]],
            widths=[0.35, 1.5, 2.9, 1.0], size=10)
    R.subsection_h("4.4.1", "What the comparison with published work does and does not support")
    R.p("Three claims are supported by the comparison. On the UMD dataset specifically, "
        "convolutional U-Nets outperform Swin-UNETR; the medRxiv benchmark ranks U-Net at "
        "0.647 above Swin-UNETR at 0.592 [1] and our independent experiments reproduce that "
        "ordering. Attention gates improve fibroid segmentation; Hu and colleagues measure "
        "+0.029 Dice from an attention gate in a controlled ablation [3] and our attention "
        "gain is significant at p = 0.0020. Through-plane context improves fibroid "
        "segmentation; two independent groups combine multiple orientations for this reason "
        "[2], [4] and our 2.5D gain is significant at p = 0.0013.")
    R.p("Three claims are not supported and are not made. We do not claim that our 0.387 is "
        "inferior to a published 0.878, because that figure derives from a different plane, a "
        "different and more favourable cohort and a different label definition. We do not "
        "claim that transformers are unsuited to this task, because ours was undertrained and "
        "the comparison was therefore not fair to it. And we do not rank the 2.5D U-Net "
        "against the Attention U-Net, because the paired test returns p = 0.9049. Making the "
        "comparison genuinely fair would require fibroid-only Dice from every study, lesion "
        "counts so that task difficulty is comparable, and matched learning rates and model "
        "sizes across our own two-dimensional and three-dimensional arms; these are the items "
        "carried into Section 6.2.")

    R.section_h("4.5", "Advantages, limitations and applications")
    R.table("Advantages of the approach taken and limitations of the present results",
            ["Advantages", "Limitations"],
            [["The comparison is controlled: five models share preprocessing, loss, "
              "schedule, seed and split, so each difference is attributable to one factor.",
              "Every reported figure comes from a single training run on a single split "
              "with seed 42, so run-to-run variability is unmeasured."],
             ["Validity is enforced in code: patient-level splitting is asserted, and the "
              "held-out set was opened exactly once after all choices were frozen.",
              "The learning rate differs between the 2D and 3D groups, confounding any "
              "comparison drawn across that boundary."],
             ["Every claimed improvement is supported by a paired significance test rather "
              "than by a difference of means.",
              "Only the fibroid class is evaluated, so the per-class behaviour that would "
              "confirm the SwinUNETR diagnosis is not yet observable."],
             ["Preprocessing follows the measured geometry of the data rather than "
              "convention, avoiding the fabrication of thirteen synthetic slices per "
              "acquired slice.",
              "SwinUNETR is undertrained; its result is not a fair assessment of "
              "transformers on this task."],
             ["Failures are diagnosed and reported, and the per-patient analysis exposes "
              "the dominant source of error rather than concealing it behind a mean.",
              "Absolute accuracy is modest. A tuned nnU-Net reaches 0.70 on this data [6]; "
              "our figures are not state of the art and are not presented as such."],
             ["The pipeline is reproducible from a fixed seed and a persisted split, and "
              "the dataset is public, so the comparison can be repeated independently.",
              "Lesion counts per patient are not yet computed, so the multiplicity question "
              "is answered in method but not in numbers."],
             ["The 105-fold data-loading improvement makes the full five-model comparison "
              "feasible within an undergraduate compute budget.",
              "A single-source dataset; no external validation across scanners, "
              "institutions or populations, and no clinical validation of any kind."]],
            widths=[2.95, 2.95], size=10)
    R.subsection_h("4.5.1", "Applications and impact")
    R.p("The immediate application of the method, were it developed to adequate accuracy, is "
        "as a first-pass contour that a radiologist verifies and corrects rather than draws "
        "from scratch, with the measurement of lesion volume and location following "
        "automatically from the mask. Reproducible measurement would additionally support "
        "serial monitoring of growth and of treatment response, which manual annotation "
        "supports poorly, and would standardise volumetric endpoints in clinical research. "
        "Given that South Asia carries the highest regional fibroid burden [1], a method "
        "built entirely on publicly available data and modest compute has particular "
        "relevance where radiologist time is the binding constraint.")
    R.p("The present results do not support any of those applications yet, and the project's "
        "more immediate contribution is methodological: a demonstration that on this dataset "
        "the choice of architecture is a second-order effect relative to inter-patient "
        "difficulty, and that reporting the per-patient distribution and the lesion count is "
        "therefore more informative than reporting a mean Dice alone.")

    R.summary("This chapter reported the implementation, including two defects whose "
              "correction was substantive — a data-loading fault that made the project "
              "infeasible until fixed, and an inert bias in the attention gate. It documented "
              "the validity controls and the pre-training gates, and presented the held-out "
              "results: the 2.5D U-Net leading at 0.387 Dice and 70.2 mm HD95, with both the "
              "2.5D and attention mechanisms significantly better than the baseline, full 3D "
              "indistinguishable from it, and the transformer failing in a manner that "
              "published work on the same dataset reproduces. The dominant finding is that "
              "inter-patient variation exceeds inter-model variation by an order of "
              "magnitude, with eleven of fifty-four patients defeating every architecture "
              "built. Six mentor review points were addressed and their resolutions recorded.")

    # ══════════════════════════════════ CHAPTER 5
    R.chapter(5, "Individual Contribution, Teamwork and Reflection")
    R.p("This chapter records how the team was organised, what each member individually "
        "contributed and can be assessed on, how the team coordinated and handled "
        "disagreement, what each member reflects on having learned, and how the project was "
        "managed, including a full disclosure of the use made of AI tools.")

    R.section_h("5.1", "Team structure, roles and responsibilities")
    R.p("The team of three adopted a role structure in which each member owned a distinct "
        "layer of the system, so that no two members were editing the same module "
        "simultaneously, while every member was required to review the work of at least one "
        "other. Roles were assigned by interest at the start of the semester and held "
        "throughout.")
    R.table("Team roles and primary responsibilities",
            ["Member", "Role", "Primary responsibilities"],
            [["Soha Chand (I007)", "Modelling lead and project coordinator",
              "2D, Attention and 2.5D model implementation and training; statistical "
              "analysis; figures; presentation and report assembly; coordination with the "
              "mentor"],
             ["Lavanyansh Kain (I029)", "Data and infrastructure lead",
              "Dataset acquisition, pairing and audit; preprocessing and caching pipeline; "
              "3D U-Net and SwinUNETR implementation and training; environment and "
              "reproducibility"],
             ["Swarangi Tillu (I062)", "Evaluation and literature lead",
              "Literature review and comparison table; evaluation protocol and metric "
              "implementation; per-patient failure analysis; verification of reported "
              "figures"]],
            widths=[1.5, 1.6, 2.8], size=10)

    R.section_h("5.2", "Individual contribution statements")
    R.subsection_h("5.2.1", "Soha Chand (I007)")
    R.p("Tasks owned. Implementation and training of the 2D U-Net baseline, the 2D Attention "
        "U-Net and the 2.5D U-Net (work packages WP4 and WP5); the statistical analysis of "
        "all held-out results including the paired Wilcoxon tests (WP8); the production of "
        "Figures 4.1 and 4.2; the mid-term presentation; and the assembly of this report and "
        "the response to the mentor review (WP10). Coordination of weekly team meetings and "
        "of communication with the faculty mentor.")
    R.p("Outputs produced. Three trained model checkpoints with their training logs; the "
        "attention-gate gradient-flow test that identified the inert bias defect described in "
        "Section 4.1.3; the 2.5D channel-stacking implementation and the anisotropy argument "
        "that motivated it; the statistical analysis script producing Table 4.7; the "
        "nineteen-slide mid-term presentation with speaker notes; and this report.")
    R.p("Specific technical contribution. The 2.5D design is the team's own contribution "
        "rather than an adopted published method. It followed from the measurement reported "
        "in Table 4.2: having established a 13:1 anisotropy, the choice between a slice-blind "
        "2D model and a 3D model trained largely on interpolated data was a false one, and "
        "stacking the two neighbouring acquired slices as additional input channels supplies "
        "through-plane context without interpolating anything. The design turned out to be "
        "the best-performing configuration in the study and to have independent support in "
        "[2] and [4].")
    R.p("Evidence IDs. EV-01 (model code), EV-04 (training logs, 2D / attention / 2.5D), "
        "EV-07 (statistics script and output), EV-09 (figures), EV-11 (mid-term deck), "
        "EV-13 (this report). See Appendix I.")

    R.subsection_h("5.2.2", "Lavanyansh Kain (I029)")
    R.p("Tasks owned. Dataset acquisition from the public UMD release, the pairing of image "
        "and label files and the audit reported in Table 4.1 (WP2); the preprocessing and "
        "caching pipeline including the resampling, normalisation and memory-mapped slice "
        "cache (WP3); the implementation and training of the 3D U-Net and the 3D SwinUNETR "
        "including the anisotropic stride configuration and foreground-guided patch sampling "
        "(WP6); and environment reproducibility, seeding and library version management.")
    R.p("Outputs produced. The audited 266-pair dataset and the persisted patient-level split; "
        "the preprocessing module; the slice-cache implementation and the benchmark "
        "establishing its 105-fold improvement; two trained three-dimensional model "
        "checkpoints with logs; the SwinUNETR overfit-gate record; and the signature-guard "
        "and patch-size fixes documented in Section 4.1.3.")
    R.p("Specific technical contribution. The diagnosis and repair of the data-loading defect "
        "described in Section 4.1.2 was the single change that made the five-model comparison "
        "feasible. Identifying that the loader was decompressing an entire volume per "
        "returned slice required profiling rather than inspection, since the code was "
        "functionally correct and produced correct outputs; only its cost was wrong. The "
        "redesign to a memory-mapped cache with a flat slice index reduced loading time by "
        "approximately two orders of magnitude.")
    R.p("Evidence IDs. EV-02 (dataset audit log), EV-03 (preprocessing and cache code), "
        "EV-05 (training logs, 3D U-Net and SwinUNETR), EV-06 (overfit-gate record), "
        "EV-12 (environment and version record). See Appendix I.")

    R.subsection_h("5.2.3", "Swarangi Tillu (I062)")
    R.p("Tasks owned. The literature review and the construction of the comparison in Table "
        "2.1, including the search that established the absence of a second public "
        "multi-fibroid dataset (WP1); the evaluation protocol and the implementation of the "
        "per-patient metrics, including Dice, HD95, ASSD, precision and recall computed in "
        "the original voxel grid (WP7); the per-patient failure analysis of Section 4.3.4 "
        "(WP9); and independent verification of every figure quoted in the presentation and "
        "this report.")
    R.p("Outputs produced. The reviewed-source comparison table and the gap analysis of "
        "Section 2.3; the evaluation module and the per-patient metrics table covering 54 "
        "patients across 5 models; the connected-component lesion-count procedure specified "
        "in Section 3.3.5; the per-patient agreement analysis reported in Table 4.8; and a "
        "verification pass recomputing every reported statistic independently from the raw "
        "per-patient results.")
    R.p("Specific technical contribution. The per-patient analysis is the project's main "
        "analytical finding and was not part of the original plan. It arose from a question "
        "about whether the mean Dice was concealing structure, and established that eleven of "
        "fifty-four patients fail on all five models while the 3D U-Net — third by mean "
        "— wins on twenty patients individually. That result reframed the project's "
        "conclusion from a ranking of architectures to a statement about inter-patient "
        "difficulty, and it is what connects the mentor's lesion-count question directly to "
        "our own results.")
    R.p("Evidence IDs. EV-08 (literature matrix), EV-10 (per-patient metrics), "
        "EV-14 (failure analysis), EV-15 (verification record). See Appendix I.")

    R.subsection_h("5.2.4", "Contribution matrix")
    R.table("Contribution matrix. P = principal owner, S = supporting contributor, "
            "R = reviewer.",
            ["Work package", "Soha (I007)", "Lavanyansh (I029)", "Swarangi (I062)"],
            [["WP1 Literature review and problem definition", "S", "R", "P"],
             ["WP2 Dataset acquisition and audit", "R", "P", "S"],
             ["WP3 Preprocessing and caching", "S", "P", "R"],
             ["WP4 2D baseline and Attention U-Net", "P", "R", "S"],
             ["WP5 2.5D U-Net", "P", "S", "R"],
             ["WP6 3D U-Net and SwinUNETR", "S", "P", "R"],
             ["WP7 Evaluation protocol and metrics", "S", "R", "P"],
             ["WP8 Statistical analysis and figures", "P", "R", "S"],
             ["WP9 Failure analysis and diagnosis", "S", "R", "P"],
             ["WP10 Presentation, report, review response", "P", "S", "S"]],
            widths=[2.6, 1.1, 1.2, 1.1],
            align_body=[None, "c", "c", "c"])

    R.section_h("5.3", "Teamwork and leadership")
    R.p("The team met weekly for a planning and review session and maintained a shared "
        "repository in which every change was attributable to its author. The working rule "
        "adopted at the outset was that no result entered the presentation or the report "
        "until a member other than its producer had reproduced it from the raw outputs. That "
        "rule caught one error of consequence during the semester: a claim about the "
        "proportion of epoch time spent on validation, which had been accurate when first "
        "measured but became wrong after the batch size changed. The figure was corrected in "
        "both the deck and the explanatory material rather than quietly dropped.")
    R.p("One substantive disagreement arose, over whether to include the 3D SwinUNETR result "
        "at all. The argument for omission was that an undertrained model produces a "
        "misleadingly poor figure and invites the conclusion that transformers do not work "
        "on this task, which our experiment does not establish. The argument for inclusion "
        "was that omitting a completed experiment because its result is unflattering is "
        "selective reporting, and that the failure is informative precisely because its cause "
        "can be diagnosed. The team resolved to include it together with an explicit "
        "diagnosis and an explicit statement that the figure does not measure what SwinUNETR "
        "can do. The subsequent discovery that [1] reports the same ordering on the same "
        "dataset validated that decision.")
    R.p("Coordination with the faculty mentor was the project's main external interaction and "
        "its most productive one. The mid-term review raised six points, of which two — "
        "the lesion-count question and the demand for justified rather than asserted model "
        "selection — changed the substance of the work rather than its presentation. "
        "Peer feedback after the mid-term presentation prompted the per-patient analysis that "
        "became the project's principal finding. Mentor and peer feedback records are "
        "collected in Appendix IV.")

    R.section_h("5.4", "Reflection by each student")
    R.subsection_h("5.4.1", "Reflection — Soha Chand (I007)")
    R.p("The decision I most want to record is the one I got wrong first. My initial "
        "presentation of this project contained performance figures that were placeholders "
        "rather than measurements, and the correct response when that was identified was not "
        "to adjust the numbers but to build the system and measure it. Everything reported in "
        "Chapter 4 exists because of that correction. The lesson I draw is specific: a figure "
        "in a deliverable must be traceable to an execution that produced it, and the time to "
        "establish that traceability is before the figure is written down, not after it is "
        "questioned.")
    R.p("Technically, the result I am most satisfied with is that the 2.5D design came out of "
        "a measurement rather than out of the literature. We measured the voxel geometry "
        "before choosing an architecture, and the 13:1 ratio made the conventional choice "
        "visibly wrong. The challenge I underestimated was statistical: I had assumed that a "
        "0.05 difference in mean Dice was obviously meaningful, and the Wilcoxon test showed "
        "that two of our four comparisons do not survive, including the one between our two "
        "best models. Learning to state 'these are tied and we will not rank them' was more "
        "useful than any model improvement. For improvement, I would plan the compute budget "
        "to allow several seeds per configuration from the start, since the single-run "
        "limitation now constrains every claim we make.")
    R.subsection_h("5.4.2", "Reflection — Lavanyansh Kain (I029)")
    R.p("The key decision I owned was to stop training and profile the data loader. For two "
        "weeks we treated slow epochs as the cost of the problem and considered reducing the "
        "dataset. Profiling showed the cost was not in the model at all but in a loader that "
        "was functionally correct and quietly wasteful, decompressing an entire volume to "
        "return one slice. The lesson is that correct code can still be the wrong code, and "
        "that a performance problem should be measured before it is designed around; had we "
        "reduced the dataset instead, we would have weakened the study to work around a bug.")
    R.p("The challenge I found hardest was the three-dimensional work, specifically "
        "accepting that the 3D U-Net should be deliberately small. It is counter-intuitive to "
        "configure a model to be weak, and I initially wanted to enlarge it until it was "
        "competitive. Understanding why the control has to be small — that otherwise a "
        "SwinUNETR result cannot be attributed to architecture rather than capacity — "
        "was the clearest lesson in experimental design I took from the semester. For "
        "improvement, I would add per-class validation logging from the first run rather than "
        "the last; we can diagnose the SwinUNETR failure only by inference because we logged "
        "fibroid Dice alone.")
    R.subsection_h("5.4.3", "Reflection — Swarangi Tillu (I062)")
    R.p("My key decision was to look at the distribution rather than the mean. The team had a "
        "ranked table and was ready to write it up, and asking what the per-patient numbers "
        "looked like produced the finding that reframed the whole project: eleven patients "
        "defeat all five models, and the model ranked third by mean wins on more individual "
        "patients than any other. The lesson is that an average is a lossy summary, and that "
        "the question 'what does this mean conceal' is worth asking of every aggregate "
        "before it is reported.")
    R.p("The challenge I did not expect came from the literature review. I began by looking "
        "for a benchmark figure to compare against and found that the published figures range "
        "from 0.59 to 0.88 and are not comparable with one another, because some are "
        "macro-averaged across tissue classes and some come from selected cohorts. Learning "
        "to read a reported Dice as a statement that requires its definition before it means "
        "anything changed how I read the field. The related finding — that four of five "
        "studies do not report how many fibroids their patients have — was what allowed "
        "us to answer the mentor's question properly instead of guessing. For improvement, I "
        "would carry out the connected-component count early, so that the per-patient failure "
        "analysis could have been explained within the semester rather than hypothesised.")

    R.section_h("5.5", "Project management, professional conduct and AI-use disclosure")
    R.subsection_h("5.5.1", "Project management and professional conduct")
    R.p("The project was managed through weekly meetings with recorded actions, a shared "
        "version-controlled repository with attributable commits, and the review rule "
        "described in Section 5.3 requiring independent reproduction of every reported "
        "result. Data were used strictly under the terms of the CC BY 4.0 licence attached to "
        "the UMD release, with attribution given in the References. No patient data were "
        "collected by the team and no attempt at re-identification was made. The team "
        "confirms that the system is a research prototype, is not a medical device, and has "
        "not been and must not be used in any clinical decision.")
    R.subsection_h("5.5.2", "AI-use disclosure")
    R.p("AI tools were used during this project in the categories permitted by the Design "
        "Experience guidelines: literature search support, coding assistance, debugging "
        "assistance, drafting and editorial support, and figure generation. The team records "
        "the following disclosure.")
    R.bullets([
        ("Where AI was used. ", "Locating candidate literature for the review; drafting and "
         "refactoring of pipeline and model code; assistance in diagnosing the data-loader "
         "performance defect and the attention-gate bias defect; generating the plotting code "
         "for Figures 3.1, 3.2 and 4.2; and drafting and editing prose in this report and the "
         "accompanying presentation."),
        ("Where AI was not used. ", "No experimental result was produced by an AI tool. All "
         "training runs, all per-patient metrics and all statistics reported in Chapter 4 "
         "were executed by the team on the team's own compute, and the outputs in the "
         "repository are the record of those executions."),
        ("How outputs were verified. ", "AI-suggested code was executed and tested before "
         "adoption, with unit tests written for the attention gate and the cache. Every "
         "literature claim was checked against the primary source, and sources that could not "
         "be retrieved are marked as such in Section 2.2.2 rather than cited for a figure. "
         "Every statistic in this report was recomputed independently from the raw "
         "per-patient results by a member who did not produce it. One AI-assisted claim — "
         "the proportion of epoch time attributable to validation — was found to be "
         "stale after a batch-size change and was corrected, which is recorded in Section 5.3."),
    ])
    R.p("A per-use log giving tool, purpose, date and the verification applied is provided in "
        "Appendix VII.", before=6)

    R.summary("This chapter set out the three-member role structure, the individual tasks, "
              "outputs and evidence identifiers for each member, and the contribution matrix "
              "against the ten work packages. It recorded the review rule that required "
              "independent reproduction of every reported result, the one substantive "
              "disagreement and how it was resolved, each member's reflection on the decision "
              "they most owned, and a full disclosure of AI use together with the verification "
              "applied. The next chapter draws the conclusions and sets out the hand-over.")

    # ══════════════════════════════════ CHAPTER 6
    R.chapter(6, "Conclusion and Future Scope")
    R.p("This chapter states what the project set out to do, what it established, and what a "
        "continuing team needs in order to take the work forward. It is the only conclusion "
        "in the report.")

    R.section_h("6.1", "Work carried out and conclusions drawn")
    R.p("The project asked whether additional spatial context improves automated fibroid "
        "segmentation on T2-weighted MRI, and answered it with a controlled experiment. "
        "Five segmentation models were trained on 266 audited image–label pairs from the "
        "public UMD dataset, split by patient into 172 training, 40 validation and 54 "
        "held-out test cases, with preprocessing, loss function, optimiser, schedule and "
        "random seed held identical across all five so that each model differed from the "
        "baseline in exactly one controlled respect. The held-out set was opened once, after "
        "all choices were frozen, and every metric was computed per patient in that patient's "
        "original voxel grid.")
    R.p("Five conclusions follow from the analysis in Chapter 4.")
    R.bullets([
        ("Additional spatial context helps, and the improvement is statistically real. ",
         "The 2.5D U-Net, which receives the two neighbouring acquired slices as additional "
         "input channels, reached the highest fibroid Dice at 0.387, the highest median at "
         "0.419 and the lowest boundary error at 70.2 mm HD95, improving on the plain "
         "baseline with p = 0.0013. The Attention U-Net, which changes only the skip "
         "connections, improved on the same baseline with p = 0.0020."),
        ("The two leading mechanisms cannot be separated. ",
         "A paired test between the 2.5D and Attention models returns p = 0.9049. The "
         "defensible claim is that either mechanism beats the plain baseline, not that one "
         "beats the other."),
        ("Full three-dimensional context, as configured here, contributed nothing measurable. ",
         "The 3D U-Net is statistically indistinguishable from the 2D baseline at p = 0.4997, "
         "although it achieved the highest precision of the five models and won on more "
         "individual patients than any other."),
        ("The transformer failed, in a manner consistent with published work. ",
         "SwinUNETR peaked at validation epoch 2 of 30 and finished at 0.148. The evidence "
         "points to a capacity-to-data mismatch rather than an implementation fault, since a "
         "26-times-smaller convolutional model on identical data scored 0.361, and the 2026 "
         "benchmark on the same dataset likewise ranks Swin-UNETR last of four architectures. "
         "The figure measures an undertrained model, not the architecture's potential."),
        ("Inter-patient variation dominates inter-model variation. ",
         "Our best and worst U-Nets differ by 0.05 in mean Dice while a single model varies "
         "by about 0.60 across patients. Eleven of fifty-four test patients score below 0.1 "
         "on all five models and six exceed 0.5 on all five. The principal determinant of "
         "performance on this dataset is therefore which patient is being segmented, not "
         "which architecture is applied."),
    ])
    R.p("The honest overall statement is this: a plain 2D U-Net converges on this data at "
        "approximately 0.34 fibroid Dice; supplying the neighbouring acquired slices raises "
        "that to approximately 0.39 with significantly better boundaries; absolute accuracy "
        "remains modest relative to a tuned nnU-Net at 0.70 [6]; and the largest remaining "
        "source of error is not architectural but is a property of a subset of patients that "
        "every architecture we built failed to segment. Establishing what distinguishes those "
        "patients is more valuable than any further architectural change.", before=6)

    R.section_h("6.2", "Future scope and hand-over notes")
    R.subsection_h("6.2.1", "Prioritised future work")
    R.table("Future work in priority order, with the rationale from this semester's findings",
            ["#", "Task", "Rationale", "Effort"],
            [["1", "Execute the connected-component lesion count across all 266 cases and "
                   "report per-lesion detection rate alongside per-patient Dice",
              "Directly answers the mentor review point F1/F2 and tests the leading "
              "explanation for the eleven universally failed patients. Procedure already "
              "specified and scripted (Section 3.3.5).", "Low"],
             ["2", "Characterise the 11 universally failed patients: lesion size, count, "
                   "FIGO type, slice count and image quality",
              "These cases dominate the error and are a property of the data, not the model "
              "(Section 4.3.4).", "Low"],
             ["3", "Add per-class validation logging and retrain SwinUNETR with "
                   "learning-rate warm-up and a longer schedule",
              "Converts the SwinUNETR diagnosis from hypothesis to measurement, and makes "
              "the transformer comparison fair (Section 4.3.3).", "Medium"],
             ["4", "Match learning rate and parameter count across the 2D and 3D arms",
              "Removes the confound identified in Section 4.2.2 so that 2D-versus-3D "
              "conclusions become controlled.", "Medium"],
             ["5", "Repeat the full comparison across several random seeds, or with "
                   "cross-validation over the development set",
              "Every figure in this report comes from one run on one split; run-to-run "
              "variability is currently unmeasured.", "High"],
             ["6", "Benchmark a tuned nnU-Net on the identical split as an upper reference",
              "Establishes how much of the gap to the published 0.70 is attributable to "
              "framework engineering rather than to architecture.", "Medium"],
             ["7", "Verify the 2026 focused-ultrasound multimodal dataset [5] for licence "
                   "terms and the presence of segmentation masks",
              "The only remaining candidate for a second dataset; status unresolved in "
              "Section 2.2.1.", "Low"],
             ["8", "External validation on data from a different scanner or institution",
              "Required before any claim of generalisation, and a precondition for any "
              "clinical consideration (Section 3.4).", "High"]],
            widths=[0.35, 2.0, 2.6, 0.75], size=10)
    R.subsection_h("6.2.2", "Hand-over notes")
    R.p("A team continuing this work should be able to reproduce every number in Chapter 4 "
        "before changing anything. The following items constitute the hand-over.")
    R.bullets([
        ("Data and split. ", "The UMD dataset is public under CC BY 4.0 [7]. The audit "
         "excludes 51 unpaired volumes, leaving 266. The patient-level split is persisted "
         "under seed 42; it must be reused unchanged, because re-splitting would invalidate "
         "any comparison with the figures reported here."),
        ("Code. ", "The notebook and modules are listed in Appendix III, together with the "
         "slice-cache implementation that makes training feasible. Two library pitfalls are "
         "recorded in Section 4.1.3: the removal of the img_size argument in MONAI 1.6, and "
         "SwinUNETR's 64-voxel minimum patch dimension. The einops package is a required "
         "dependency of MONAI's SwinUNETR and is not installed by default."),
        ("Evaluation. ", "The held-out 54 patients should remain closed while new "
         "configurations are developed, and be opened only for a final comparison. If the "
         "set is reopened repeatedly during development the reported figures cease to be a "
         "held-out measurement."),
        ("Known defects already fixed. ", "The data-loader decompression fault and the inert "
         "bias in the attention gate are both corrected; the gradient-flow test that detects "
         "the latter should be retained, since the defect is silent."),
        ("Open questions carried forward. ", "The lesion count per patient, the cause of the "
         "eleven universal failures, and whether SwinUNETR's collapse is attributable to the "
         "class-averaged loss as hypothesised. Tasks 1 to 3 in Table 6.1 address these "
         "directly and are the recommended starting point."),
    ])

    R.summary("This chapter concluded that supplying additional spatial context produces a "
              "statistically significant improvement in fibroid segmentation on this dataset, "
              "that the two mechanisms tested cannot be separated from each other, that full "
              "3D as configured added nothing measurable, and that the transformer failed in "
              "a manner the published literature reproduces. Its principal conclusion is that "
              "inter-patient variation exceeds inter-model variation by an order of magnitude, "
              "which redirects the next stage of work from architecture toward understanding "
              "which patients fail and why. Eight prioritised tasks and a hand-over record "
              "have been set out so that the project can continue without repeating this "
              "semester's work.")
