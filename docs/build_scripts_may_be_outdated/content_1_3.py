"""Chapters 1-3."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from content_front import TEAM, MENTOR

FIG = "/home/claude/fib/figs/"


def build(R):
    # ══════════════════════════════════ CHAPTER 1
    R.chapter(1, "Introduction")
    R.p("This chapter introduces the clinical problem the project addresses, explains why "
        "an automated measurement of uterine fibroids on MRI is worth building, states the "
        "problem and the stakeholders it serves, lists the objectives against which the work "
        "is assessed, records where this semester's work sits relative to any earlier work, "
        "and sets out how the remainder of the report is organised.")

    R.section_h("1.1", "Background of the project topic")
    R.p("Uterine fibroids, clinically termed leiomyomas, are benign smooth-muscle tumours of "
        "the uterus and the most common tumour of the female reproductive tract. Global "
        "burden-of-disease estimates place the number of women living with fibroids at "
        "approximately 119.5 million, and South Asia carries the highest regional burden of "
        "any world region [1]. The condition is frequently symptomatic, producing heavy "
        "menstrual bleeding, pelvic pain, pressure effects on the bladder and bowel, and "
        "subfertility, and it is one of the leading indications for hysterectomy.")
    R.p("Magnetic resonance imaging is the reference modality for characterising fibroids "
        "before treatment. T2-weighted imaging in particular distinguishes fibroid tissue "
        "from the surrounding myometrium and the endometrial cavity with good soft-tissue "
        "contrast, and it is on T2-weighted sequences that radiologists identify each lesion. "
        "The clinical decision that follows — whether to manage medically, to perform a "
        "myomectomy, to embolise the uterine artery, or to treat with high-intensity focused "
        "ultrasound — depends directly on three measured quantities: the size of each "
        "fibroid, how many there are, and where each sits relative to the endometrial cavity "
        "and the serosal surface. The last of these is formalised in the FIGO classification, "
        "which assigns each fibroid a type from 0 to 8 according to its position.")
    R.p("Obtaining those three quantities currently requires a radiologist to outline each "
        "lesion by hand on every slice on which it appears. A pelvic T2 study in the dataset "
        "used here contains between 20 and 30 slices, and a patient may carry several "
        "fibroids. The manual process is therefore slow, it varies between observers, and it "
        "is rarely repeated identically at follow-up, which makes quantitative monitoring of "
        "growth or of treatment response difficult in routine practice. Automatic "
        "segmentation — assigning every voxel in the volume to a tissue class — is "
        "the computational task that would make those measurements fast, repeatable and "
        "available at every follow-up study.")

    R.section_h("1.2", "Motivation and scope of the report")
    R.p("Deep learning has produced convincing results on many medical segmentation tasks, "
        "and a reader encountering the literature could reasonably conclude that fibroid "
        "segmentation is solved. Our motivation for this project was the opposite "
        "observation: reported Dice scores for fibroid segmentation vary enormously between "
        "studies, from roughly 0.59 to 0.88, and the variation tracks not the sophistication "
        "of the architecture but the dataset, the imaging plane and — critically — "
        "what exactly is being averaged. A study that reports a macro-averaged Dice over all "
        "tissue classes including the large, easy uterine wall is not measuring the same "
        "thing as a study that reports Dice on the fibroid class alone.")
    R.p("We therefore scoped the project not as an attempt to beat a published number, which "
        "we could not do fairly on a different dataset with a different label definition, but "
        "as a controlled experiment on one question: how much does additional spatial context "
        "actually contribute to fibroid segmentation, and is the contribution statistically "
        "real? This question is answerable with the resources available to an undergraduate "
        "team, it produces a result that is useful whichever way it comes out, and it forces "
        "the experimental discipline — patient-level splitting, a held-out set opened "
        "once, and paired significance testing — that makes any conclusion defensible.")
    R.p("The scope of this report is the work of the current semester of registration: "
        "dataset acquisition and audit, the preprocessing and caching pipeline, the "
        "implementation and training of five segmentation models, the evaluation protocol, "
        "the held-out test results and their statistical analysis, the literature comparison "
        "carried out in response to mentor review, and the per-patient failure analysis. "
        "Clinical validation, prospective data collection and deployment are explicitly "
        "outside scope and are discussed in Section 6.2 as future work.")

    R.section_h("1.3", "Problem statement, need and stakeholders")
    R.subsection_h("1.3.1", "Problem statement")
    R.p("Given a T2-weighted magnetic resonance volume of the female pelvis, produce a "
        "voxel-wise segmentation mask identifying uterine fibroid tissue, and quantify how "
        "the accuracy of that segmentation changes as the model is given progressively more "
        "spatial context — a single slice, a slice with its immediate neighbours, or a "
        "full three-dimensional patch — while every other experimental factor is held "
        "constant.")
    R.subsection_h("1.3.2", "Need")
    R.p("The need arises from the mismatch between what clinical decisions require and what "
        "manual annotation can supply. Treatment selection requires per-lesion size, count "
        "and location; manual outlining supplies these slowly, inconsistently and usually "
        "only once. An automated measurement that is reproducible by construction would "
        "support serial monitoring, standardise reporting between observers, and reduce the "
        "time cost of quantitative assessment. A secondary need, which emerged during this "
        "project, is methodological: the published literature does not consistently report "
        "how many fibroids its patients carry, even though lesion multiplicity changes the "
        "difficulty of the task substantially. Section 2.3 develops this point.")
    R.subsection_h("1.3.3", "Stakeholders and users")
    R.table("Stakeholders and the benefit each would derive",
            ["Stakeholder", "Interest in the system", "Benefit"],
            [["Radiologist", "Produces the segmentation today, by hand",
              "A first-pass contour to verify and correct rather than draw from scratch; "
              "reduced reporting time"],
             ["Gynaecologist / surgeon", "Uses size, count and FIGO location to plan treatment",
              "Consistent quantitative measurements, comparable across follow-up studies"],
             ["Patient", "Receives the treatment decision",
              "More consistent assessment; objective tracking of growth or treatment response"],
             ["Clinical researcher", "Needs volumetric endpoints across cohorts",
              "Reproducible measurement that does not vary with the observer"],
             ["This project team", "Design Experience learning outcomes",
              "A controlled, statistically tested comparison and a documented methodology"]],
            widths=[1.3, 2.1, 2.5])

    R.section_h("1.4", "Objectives and expected outcomes")
    R.table("Objectives, expected outcomes and where each is evidenced in this report",
            ["#", "Objective", "Expected outcome", "Evidenced in"],
            [["O1", "Acquire and independently audit a publicly released, expertly "
                    "annotated fibroid MRI dataset",
              "A verified set of image–label pairs with documented exclusions and a "
              "reproducible patient-level split", "4.1.1, 4.2.1"],
             ["O2", "Build a preprocessing pipeline appropriate to the measured geometry "
                    "of the data rather than to convention",
              "Resampling and normalisation decisions justified by measured voxel spacing",
              "3.3.2, 4.1.2"],
             ["O3", "Implement five segmentation models, each isolating one experimental "
                    "variable",
              "Five trained models sharing preprocessing, loss, schedule and seed",
              "3.2, 3.3.3, 4.1.3"],
             ["O4", "Define and execute an evaluation protocol that cannot inflate results",
              "Patient-level split, held-out test opened once, metrics computed in the "
              "original voxel grid", "3.3.4, 4.2"],
             ["O5", "Determine whether additional spatial context improves segmentation, "
                    "with statistical evidence",
              "Paired significance tests for every comparison against the baseline", "4.3.2"],
             ["O6", "Diagnose and report failures honestly rather than reporting only the "
                    "best model",
              "A documented diagnosis of the transformer failure and a per-patient failure "
              "analysis", "4.3.3, 4.3.4"],
             ["O7", "Position the work against recent published studies on the same modality",
              "A comparison table with explicit non-comparability caveats", "2.2, 4.4"]],
            widths=[0.4, 1.8, 2.2, 1.0])

    R.section_h("1.5", "Project context and continuity")
    R.p("This project is registered under the VIP (Vertically Integrated Project) vertical of "
        "Design Experience I. It is a new project initiated by the present team in the "
        "current semester of registration; it does not continue a build from an earlier team, "
        "and no earlier semester's code, data or results are carried forward. All code, "
        "preprocessing, training runs, evaluation scripts, figures and statistical analysis "
        "reported here were produced by the three authors during this semester. Where the "
        "work rests on external contributions, those are the publicly released UMD dataset "
        "and the open-source libraries listed in Section 4.1, both cited in the References.")
    R.p("The project has no external industry or community partner. The one significant "
        "external input to the direction of the work was the mentor review held after the "
        "mid-term presentation, which raised six specific points. Section 4.4 records each "
        "point, the change made in response and where the change appears in this report; "
        "that section is the project's main record of iteration.")

    R.section_h("1.6", "Organization of the report")
    R.p("Chapter 2 reviews the domain and the relevant literature, compares five recent "
        "MRI-based fibroid segmentation studies in a single table, and identifies the gap "
        "that defines our problem. Chapter 3 derives requirements from the stakeholder needs, "
        "sets out the design alternatives we considered with a decision matrix and the "
        "reasons for the selection, describes the selected architecture and methodology, "
        "addresses standards and ethical constraints, and gives the project plan and task "
        "allocation. Chapter 4 reports the implementation, the verification and validation "
        "procedure, the held-out test results with their statistical analysis, the feedback "
        "received and the iterations it produced, and an assessment of advantages and "
        "limitations. Chapter 5 records team structure, each member's individual "
        "contribution, teamwork, individual reflections, and the disclosure of AI-tool use. "
        "Chapter 6 states the conclusions drawn from Chapter 4 and the hand-over notes for "
        "continuation. References follow in IEEE numbering, and Appendices I to VII hold the "
        "evidence register, specifications, source code, meeting records, vertical-specific "
        "evidence, outputs and the AI-use disclosure log.")

    R.summary("This chapter established that fibroid treatment planning depends on measured "
              "lesion size, count and location; that these are currently obtained by slow and "
              "variable manual outlining; and that the project's contribution is a controlled "
              "test of how much spatial context improves automated segmentation, assessed "
              "against seven stated objectives. The next chapter examines the domain and the "
              "published work that bears on those objectives.")

    # ══════════════════════════════════ CHAPTER 2
    R.chapter(2, "Background Study")
    R.p("This chapter sets out the technical context in which the project sits, reviews the "
        "datasets and the recent published methods for fibroid segmentation on MRI, compares "
        "those studies on the dimensions that determine whether their results are "
        "comparable, and identifies the gap that our problem definition addresses.")

    R.section_h("2.1", "Overview of the domain and its context")
    R.subsection_h("2.1.1", "Segmentation as a computational task")
    R.p("Image segmentation assigns a class label to every picture element. In three "
        "dimensions the element is a voxel, and a segmentation of a pelvic MRI volume "
        "assigns each voxel to background, uterine wall, endometrial cavity or fibroid. The "
        "dominant architecture for medical segmentation is the U-Net [8], an encoder–"
        "decoder network in which the encoder progressively reduces spatial resolution while "
        "increasing feature depth, the decoder restores resolution, and skip connections "
        "carry high-resolution detail from encoder to decoder so that fine boundaries are "
        "not lost in the bottleneck. Nearly every architecture considered in this project is "
        "a variant of that design.")
    R.subsection_h("2.1.2", "Why class imbalance dominates this problem")
    R.p("Fibroid tissue occupies a very small fraction of a pelvic volume. In our training "
        "split the fibroid class accounts for 0.69 per cent of voxels. This single fact "
        "governs both the choice of loss function and the choice of metric. A classifier "
        "that labels every voxel background — that is, one that does nothing at all "
        "— achieves 97.99 per cent voxel accuracy on this data while detecting no "
        "fibroid whatsoever. Accuracy is therefore not reported anywhere in this project. "
        "The Dice similarity coefficient, which measures the overlap between predicted and "
        "reference regions and is defined as twice the intersection divided by the sum of "
        "the two region sizes, is scale-invariant and does not reward predicting background, "
        "which is why it is the standard metric in this field and the primary metric here.")
    R.subsection_h("2.1.3", "Anisotropy and why it matters")
    R.p("Clinical pelvic MRI is acquired as a stack of relatively thick slices with fine "
        "resolution within each slice. In the dataset used here the in-plane voxel spacing "
        "has a median of 0.4839 mm while the median slice thickness is 6.325 mm, a ratio of "
        "approximately 13 to 1. This anisotropy is the central technical constraint of the "
        "project. It means that a conventional three-dimensional pipeline, which resamples "
        "volumes to isotropic one-millimetre voxels before training, would be interpolating "
        "roughly thirteen synthetic slices for every slice the scanner actually acquired and "
        "then training a model on that interpolated material. Section 3.2 shows how this "
        "measurement drove three separate design decisions.")

    R.section_h("2.2", "Review of relevant sources")
    R.subsection_h("2.2.1", "Datasets")
    R.p("The Uterine Myoma MRI Dataset (UMD) [7] is, to our knowledge, the only large "
        "publicly released fibroid MRI dataset with pixel-level expert annotation. It "
        "contains sagittal T2-weighted studies released under a CC BY 4.0 licence, annotated "
        "across four tissue classes and covering all FIGO types. Its public release is what "
        "makes an independently reproducible comparison possible at all, and it is the "
        "dataset used throughout this project.")
    R.p("Three further datasets appear in the recent literature but are not publicly "
        "available. Hu and colleagues [3] use an institutional cohort of 245 patients from "
        "Chongqing Haifu Hospital, acquired in the axial plane; the cohort consists of "
        "candidates for high-intensity focused ultrasound ablation, a selected population "
        "that typically presents with one dominant, large and clearly bounded fibroid. Zhao "
        "and colleagues [4] use a cohort of 620 patients from Beijing Tongren Hospital with "
        "1,853 multi-planar scans. A multimodal dataset associated with focused ultrasound "
        "ablation surgery was released in Scientific Data in 2026 [5]; we identified it late "
        "in our literature search and have not confirmed its licence terms or whether it "
        "includes segmentation masks, so we record it as a candidate for verification rather "
        "than as an available resource.")
    R.subsection_h("2.2.2", "Methods reported on fibroid MRI")
    R.p("Zhang and colleagues [6] apply nnU-Netv2 [10], a self-configuring framework that "
        "derives its own preprocessing, patch size and training schedule from the dataset, "
        "to the UMD release and report a myoma Dice of 0.70 ± 0.27. This is the most "
        "directly relevant published result to our own, since it uses the same public data "
        "and reports a fibroid-specific figure. The standard deviation of 0.27 is itself "
        "informative: it indicates that even a strong, auto-configured method produces "
        "widely varying per-patient results on this data, which anticipates our own "
        "per-patient findings in Section 4.3.4.")
    R.p("Hu and colleagues [3] propose a three-dimensional VNet variant with deep "
        "supervision and an attention gate, reporting a Dice of 0.878 ± 0.037 on their "
        "institutional axial cohort. The figure is much higher than any reported on UMD, but "
        "the comparison is confounded by the selected HIFU-candidate population. The more "
        "useful element of that paper for our purposes is its ablation study, which "
        "attributes an improvement of 0.029 Dice specifically to the attention gate; that is "
        "a controlled measurement of the same mechanism we test in our Attention U-Net.")
    R.p("Zhao and colleagues [4] reconstruct a volume from multi-planar acquisitions and "
        "apply a foundation-model-guided segmentation approach, reporting a Dice of 0.706 on "
        "the Tongren cohort. Their motivation for combining planes — that a single "
        "sagittal or axial stack is too coarse through-plane to resolve lesion boundaries "
        "reliably — is the same reasoning that led us to the 2.5D design, arrived at "
        "independently from our own anisotropy measurement. Liu and colleagues [2] likewise "
        "combine multiple orientations for detection and segmentation of fibroids. We were "
        "unable to retrieve the full text of [2] during the review period and therefore cite "
        "it for its stated approach only, without quoting a performance figure.")
    R.p("The most useful source for architecture selection is a 2026 medRxiv benchmark [1] "
        "that evaluates four modern architectures across UMD and three further uterine MRI "
        "datasets. It reports a macro-averaged Dice ordering of nnU-Net 0.761, MedNeXt "
        "0.722, U-Net 0.647 and Swin-UNETR 0.592. Two features of this result matter here. "
        "First, the reported figure is a macro average across all tissue classes, including "
        "the large and comparatively easy uterine wall, so it is not comparable with a "
        "fibroid-only Dice. Second, the ordering places the transformer last and the "
        "convolutional architectures ahead of it on exactly the dataset we use — a "
        "finding our own experiments reproduce independently, as reported in Section 4.3.3.")
    R.subsection_h("2.2.3", "Comparison of the reviewed sources")
    R.table("Comparison of recent MRI-based fibroid segmentation studies. All studies listed "
            "use T2-weighted MRI. The final column records whether the study reports the "
            "number of fibroids per patient.",
            ["Study", "Dataset / availability", "Patients", "Plane", "Method",
             "Fibroid Dice", "Lesion count reported"],
            [["Zhang et al., 2025 [6]", "UMD (public)", "300", "Sagittal", "nnU-Netv2 3D",
              "0.70 ± 0.27", "No"],
             ["Hu et al., 2025 [3]", "Chongqing Haifu (private)", "245", "Axial",
              "3D VNet + deep supervision + attention gate", "0.878 ± 0.037", "No"],
             ["Zhao et al., 2026 [4]", "Tongren (private)", "620", "Multi-planar",
              "Foundation-model-guided (nnU-Net based)", "0.706",
              "Yes — 270 lesions in 100 test patients (≈ 2.7 each)"],
             ["medRxiv benchmark, 2026 [1]", "UMD + 3 further sets", "740", "Mixed T2",
              "nnU-Net / MedNeXt / U-Net / Swin-UNETR", "0.761 (macro, all classes)",
              "Noted as a challenge; not counted"],
             ["Liu et al., 2025 [2]", "Institutional", "Not stated", "Multi-orientation",
              "Detection and segmentation", "Full text not retrieved", "No"],
             ["This project", "UMD (public)", "266", "Sagittal", "2.5D U-Net",
              "0.387 ± 0.315", "Procedure defined; counts pending (Section 6.2)"]],
            widths=[1.1, 1.1, 0.55, 0.65, 1.2, 0.95, 0.85], size=9.5)
    R.p("Three observations follow from the table. First, every study listed uses "
        "T2-weighted MRI, so the modality is consistent across the comparison. Second, the "
        "reported Dice values are not directly comparable: [1] reports a macro average "
        "across tissue classes while the others report fibroid-specific figures, and [3] "
        "draws its cohort from a selected and therefore easier population. Third, and most "
        "significantly, only one of the five published studies reports how many fibroids its "
        "patients carry.", before=4)

    R.section_h("2.3", "Gap identified and problem definition")
    R.subsection_h("2.3.1", "Gaps identified")
    R.table("Gaps identified in the reviewed literature and the response adopted in this "
            "project",
            ["#", "Gap identified", "Response in this project"],
            [["G1", "Reported Dice values are not comparable across studies because label "
                    "definition (fibroid-only versus macro-average) and cohort selection "
                    "differ, yet comparisons are routinely drawn as though they were.",
              "We report fibroid-only Dice, state the label definition explicitly, and set "
              "out in Section 4.4 what the comparison does and does not support."],
             ["G2", "Lesion multiplicity is almost never reported. Four of the five reviewed "
                    "studies do not state how many fibroids their patients carry, although "
                    "multiplicity changes task difficulty substantially.",
              "We establish that UMD documents FIGO type but not lesion count, and define a "
              "connected-component procedure to recover counts and report per-lesion "
              "detection (Sections 3.3.5 and 6.2)."],
             ["G3", "Architecture comparisons generally vary capacity and architecture "
                    "together, so a transformer result cannot be attributed to the "
                    "architecture rather than to the parameter count.",
              "The 3D U-Net is deliberately configured at 0.60 M parameters as a "
              "convolutional control against the 15.70 M-parameter SwinUNETR on identical "
              "data (Section 3.2.3)."],
             ["G4", "Mean Dice is reported without the per-patient distribution, concealing "
                    "whether a model is uniformly mediocre or excellent on some cases and "
                    "failing on others.",
              "We report per-patient distributions, the count of universally failed cases "
              "and per-patient winners (Section 4.3.4)."],
             ["G5", "Improvements are often reported without a paired significance test, so "
                    "it is not established that the difference exceeds run-to-run variation.",
              "Every comparison against the baseline is tested with a paired Wilcoxon "
              "signed-rank test (Section 4.3.2)."]],
            widths=[0.4, 2.6, 2.9], size=10)
    R.subsection_h("2.3.2", "Resulting problem definition")
    R.p("The gaps above sharpen the problem statement of Section 1.3.1 into the definition "
        "this project actually executes. Using the publicly available UMD dataset, train a "
        "set of segmentation models that differ from one another in exactly one controlled "
        "respect — the amount of spatial context supplied, or the presence of attention, "
        "or the architectural family — while holding preprocessing, loss function, "
        "schedule, random seed and data split constant. Evaluate them on a patient-level "
        "held-out set using fibroid-only Dice together with boundary and detection metrics, "
        "establish with paired significance testing which differences are real, and report "
        "the per-patient distribution alongside the mean so that the character of the "
        "remaining error is visible.")

    R.summary("This chapter established the technical context of fibroid segmentation, in "
              "particular the 0.69 per cent class prevalence that rules out accuracy as a "
              "metric and the 13:1 anisotropy that rules out conventional isotropic "
              "resampling. It compared five recent T2-weighted MRI studies, showed that their "
              "Dice values are not directly comparable, and identified five gaps — "
              "notably that lesion multiplicity is almost never reported. The next chapter "
              "turns these gaps into requirements and design decisions.")

    # ══════════════════════════════════ CHAPTER 3
    R.chapter(3, "Design and Development Process")
    R.p("This chapter traces the path from the needs identified in Chapters 1 and 2 to the "
        "system that was built. It states the requirements, records the design alternatives "
        "considered and the reasoning behind each decision, describes the selected "
        "architecture and methodology in sufficient detail for reproduction, addresses the "
        "standards and ethical constraints applicable to medical imaging work, and sets out "
        "the project plan and division of work.")

    R.section_h("3.1", "Stakeholder needs and specifications")
    R.table("Requirements derived from the stakeholder needs of Section 1.3.3",
            ["ID", "Requirement", "Type", "Acceptance criterion"],
            [["R1", "The system shall produce a voxel-wise fibroid mask from a T2-weighted "
                    "sagittal MRI volume", "Functional",
              "A NIfTI mask is produced for every test volume in the original voxel grid"],
             ["R2", "Evaluation shall not permit any patient's data to appear in both "
                    "training and evaluation", "Validity",
              "Split disjointness asserted in code; assertion passes for all 266 cases"],
             ["R3", "The held-out test set shall be used exactly once, after all design and "
                    "hyper-parameter choices are frozen", "Validity",
              "Test evaluation executed once; no model or setting changed afterwards"],
             ["R4", "Reported metrics shall not be inflatable by predicting background",
              "Validity", "Dice, HD95, ASSD, precision and recall reported; accuracy not "
              "reported"],
             ["R5", "Compared models shall differ in exactly one controlled respect",
              "Experimental", "Identical preprocessing, loss, optimiser, schedule, seed and "
              "split across all five models"],
             ["R6", "Preprocessing shall not fabricate data that the scanner did not acquire",
              "Technical", "No through-plane interpolation; slice thickness left at native "
              "value"],
             ["R7", "Any claimed improvement shall be supported by a paired statistical test",
              "Analytical", "Wilcoxon signed-rank p-value reported for every comparison "
              "against the baseline"],
             ["R8", "Training shall complete within the compute budget available to the team",
              "Constraint", "All five models trained within a single GPU session"],
             ["R9", "The full pipeline shall be reproducible from a fixed seed and a stored "
                    "split", "Reproducibility",
              "Seed 42 set for all libraries; split persisted to splits.json"]],
            widths=[0.4, 1.9, 0.8, 2.3], size=10)

    R.section_h("3.2", "Design alternatives considered and the decision")
    R.subsection_h("3.2.1", "Alternative A: adopt nnU-Net and tune it")
    R.p("The first alternative was to adopt nnU-Net [10], which auto-configures preprocessing, "
        "patch size, batch size, normalisation and schedule per dataset, and which [1] and "
        "[6] both show to be the strongest performer on this data. Adopting it would almost "
        "certainly have produced a higher Dice than anything we report here. We rejected it "
        "for the specific reason that it answers the wrong question. nnU-Net changes many "
        "variables simultaneously and by design; a result obtained from it would tell us "
        "that a well-engineered framework performs well, which is already established in "
        "[1] and [6], but it would tell us nothing about the contribution of spatial context, "
        "because the framework would be free to alter patch size, resampling and schedule "
        "between configurations. The learning objective of this Design Experience is a "
        "controlled experiment, not a leaderboard position, and a controlled experiment "
        "requires that we hold everything constant deliberately.")
    R.subsection_h("3.2.2", "Alternative B: full 3D pipeline with isotropic resampling")
    R.p("The second alternative was the conventional volumetric recipe: resample every "
        "volume to isotropic 1 mm³ voxels and train a 3D network. We rejected isotropic "
        "resampling on the evidence of our own measurement. With a median in-plane spacing "
        "of 0.4839 mm and a median slice thickness of 6.325 mm, isotropic resampling "
        "requires the interpolation of approximately thirteen synthetic slices for every "
        "acquired slice. The network would then be trained largely on interpolated material, "
        "and any apparent through-plane detail it learned would be an artefact of the "
        "interpolation rather than a property of the anatomy. We instead resample in-plane "
        "only and retain native slice thickness, and we give the 3D U-Net anisotropic "
        "strides so that it does not downsample through-plane until the deepest levels.")
    R.subsection_h("3.2.3", "Alternative C: five models, each isolating one variable")
    R.p("The selected alternative builds five models that share everything except one "
        "controlled factor each. The 2D U-Net establishes the reference point. The Attention "
        "U-Net receives identical input and differs only in the attention gates on the skip "
        "connections, so any difference is attributable to attention alone; [3] provides an "
        "independent measurement of the same mechanism. The 2.5D U-Net uses the identical "
        "U-Net body and parameter count but receives the two neighbouring slices as "
        "additional input channels, so any difference is attributable to through-plane "
        "context alone; [2] and [4] motivate the same idea from multi-planar acquisition. "
        "The 3D U-Net and the 3D SwinUNETR receive identical three-dimensional patches from "
        "the identical loader.")
    R.p("The role of the 3D U-Net requires explanation because it appears to be a weak "
        "configuration and is deliberately so. It is built at 0.60 million parameters against "
        "SwinUNETR's 15.70 million — a factor of twenty-six. Its purpose is to serve as "
        "a convolutional control. Had the transformer outperformed a comparably sized "
        "convolutional network, the result would have been ambiguous between two "
        "explanations: that the transformer architecture is superior, or that the larger "
        "model is simply better. By holding the data, loader, learning rate and patch "
        "sampling identical while varying capacity by a factor of twenty-six, the comparison "
        "becomes interpretable in either direction. Without this control a SwinUNETR result "
        "would have been uninterpretable.")
    R.table("Decision matrix for the three design alternatives. Scores are 1 (poor) to 5 "
            "(excellent) against weighted criteria; the weighted total determines the "
            "selection.",
            ["Criterion (weight)", "A: nnU-Net", "B: isotropic 3D", "C: five controlled models"],
            [["Answers the stated research question (0.30)", "2", "2", "5"],
             ["Scientific validity of the comparison (0.25)", "3", "3", "5"],
             ["Fidelity to the measured data geometry (0.20)", "4", "1", "5"],
             ["Expected absolute Dice (0.10)", "5", "3", "3"],
             ["Feasible within the compute budget (0.10)", "2", "2", "4"],
             ["Learning value for the team (0.05)", "2", "3", "5"],
             ["Weighted total", "2.95", "2.20", "4.75"]],
            widths=[2.4, 1.1, 1.1, 1.4], align_body=[None, "c", "c", "c"])
    R.p("Alternative C was selected. We record explicitly that this decision trades absolute "
        "accuracy for interpretability: the Dice values reported in Chapter 4 are lower than "
        "those a tuned nnU-Net would produce on the same data, and Section 4.5 states this "
        "as a limitation rather than presenting our figures as state of the art.", before=4)

    R.section_h("3.3", "Selected design: architecture and methodology")
    R.subsection_h("3.3.1", "System overview")
    R.p("The pipeline comprises four stages ahead of the models — data preparation, "
        "preprocessing, caching and training — followed by a common evaluation stage. "
        "Figure 3.1 shows the arrangement. Every model consumes the same cached, preprocessed "
        "data and is evaluated by the same routine, which is the mechanism by which "
        "requirement R5 is satisfied.")
    R.figure(FIG + "fig3_1_pipeline.png",
             "Overall pipeline. The four upper stages are shared by all five models; the "
             "difference between models lies solely in what each is allowed to see.",
             width=6.0)
    R.subsection_h("3.3.2", "Preprocessing design")
    R.p("Each volume is loaded from NIfTI, with the image as float32 and the label as int16. "
        "Resampling is applied in-plane only, to a uniform 1.0 × 1.0 mm grid, with "
        "linear interpolation for the image and nearest-neighbour interpolation for the "
        "label. The use of nearest-neighbour interpolation for labels is not a stylistic "
        "preference but a correctness requirement: smooth interpolation of a categorical "
        "label map produces fractional values such as 2.4 lying between the cavity and "
        "fibroid classes, which correspond to no class at all and silently corrupt the "
        "reference annotation without raising any error.")
    R.p("Intensity normalisation is performed per volume as a z-score computed over non-zero "
        "voxels only. A pelvic MRI volume is largely empty air surrounding the body; "
        "including that background in the statistics pulls the mean toward zero and "
        "compresses the dynamic range across the soft tissue, which is the only region of "
        "interest. Restricting the statistics to non-zero voxels preserves contrast where it "
        "is needed. Preprocessed volumes are cached as memory-mapped arrays with the image "
        "stored as float16 and the label as uint8, together with the native shape, spacing "
        "and affine so that predictions can be returned to the original grid for evaluation.")
    R.subsection_h("3.3.3", "Model configurations")
    R.table("Configuration of the five models. The controlled variable is given in the final "
            "column; all other factors are identical across models.",
            ["Model", "Input", "Parameters", "Controlled variable isolated"],
            [["2D U-Net", "1 slice, 1 channel", "7.76 M", "None — reference baseline"],
             ["2D Attention U-Net", "1 slice, 1 channel", "7.86 M",
              "Attention gates on skip connections"],
             ["2.5D U-Net", "3 adjacent slices as 3 channels", "7.76 M",
              "Through-plane context"],
             ["3D U-Net", "128 × 128 × 32 patch", "0.60 M",
              "Volumetric context; convolutional control"],
             ["3D SwinUNETR", "128 × 128 × 32 patch", "15.70 M",
              "Transformer encoder in place of convolutions"]],
            widths=[1.4, 1.6, 0.9, 2.0])
    R.p("The 3D U-Net uses anisotropic strides of (2,2,1), (2,2,1) and (2,2,2) through its "
        "encoder, so that the first two downsampling stages reduce resolution in-plane only "
        "and through-plane downsampling is deferred until the deepest level. This follows "
        "directly from the 13:1 anisotropy of Section 2.1.3: downsampling through-plane "
        "early would discard most of the already-sparse slice information. Three-dimensional "
        "patches are sampled with foreground guidance at a ratio of 0.7, meaning seventy per "
        "cent of sampled patches are centred on a voxel belonging to a non-background class; "
        "without this, the overwhelming majority of randomly positioned patches would contain "
        "no fibroid at all and the model would receive almost no useful gradient signal.",
        before=4)
    R.subsection_h("3.3.4", "Loss function, training schedule and evaluation protocol")
    R.p("The loss combines cross-entropy and soft Dice in equal parts. The two terms are "
        "complementary. Cross-entropy evaluates each voxel independently and supplies useful "
        "gradients from the first iteration, whereas soft Dice evaluates the predicted region "
        "as a whole and is scale-invariant, so a small fibroid contributes as much to the "
        "loss as the large uterine wall. Early in training, when predictions barely overlap "
        "the reference at all, the Dice term provides almost no gradient; cross-entropy "
        "drives the initial descent and Dice shapes the result thereafter. Class weights in "
        "the cross-entropy term are set to the inverse square root of class frequency rather "
        "than the inverse of frequency. Pure inverse-frequency weighting would assign the "
        "rarest class on the order of thirty thousand times the weight of background, so a "
        "single misclassified voxel would destabilise training; the square root compresses "
        "the ratio to approximately 175 to 1, which remains strongly corrective but is "
        "numerically stable.")
    R.p("Evaluation is performed with sliding-window inference and Gaussian blending for the "
        "three-dimensional models, and slice-wise for the two-dimensional models. Predictions "
        "are returned to the original voxel grid of each scan before any metric is computed, "
        "so that reported distances are in the patient's own millimetres rather than in "
        "resampled units. Five metrics are reported per patient: Dice, the 95th-percentile "
        "Hausdorff distance, the average symmetric surface distance, precision and recall. "
        "Dice measures overlap, HD95 and ASSD measure boundary error, and precision and "
        "recall separate the two distinct ways a model can be wrong — marking tissue "
        "that is not fibroid, and failing to mark tissue that is.")
    R.subsection_h("3.3.5", "Lesion-count procedure (added after mentor review)")
    R.p("Because the UMD release documents FIGO type but not the number of fibroids per "
        "patient, and because per-patient Dice computed over a merged fibroid class cannot "
        "distinguish between missing one lesion entirely and outlining every lesion poorly, "
        "we specified a connected-component procedure to recover lesion counts from the "
        "label volumes themselves. Each label volume is binarised on class 3, and spatially "
        "disconnected groups of voxels under 26-connectivity are counted as distinct "
        "lesions, with a minimum volume threshold applied to reject annotation noise. The "
        "resulting counts permit a per-lesion detection rate to be reported alongside "
        "per-patient overlap. The procedure is specified and scripted (Appendix III) but has "
        "not been executed across the full dataset within this semester; no count is "
        "therefore quoted anywhere in this report, and the task is carried into Section 6.2.")

    R.section_h("3.4", "Standards, constraints, safety, ethical, societal and environmental "
                       "considerations")
    R.table("Standards, constraints and considerations applied",
            ["Area", "Consideration and how it was addressed"],
            [["Data provenance and licensing",
              "All data derive from the publicly released UMD dataset [7], distributed under "
              "CC BY 4.0. No data were collected from patients by this team, and no "
              "institutional data were used. The licence is attributed in the References."],
             ["Patient privacy",
              "The released volumes are de-identified by the dataset authors. No attempt was "
              "made to re-identify any subject, and no patient-identifying field is used "
              "anywhere in the pipeline; cases are referenced only by the anonymised case "
              "identifiers supplied in the release."],
             ["Medical-device and clinical-use constraints",
              "The system is a research prototype. It is not a medical device, has not "
              "undergone any regulatory assessment, and is not used, and must not be used, "
              "for any clinical decision. This limitation is stated in Sections 4.5 and 6.2."],
             ["Imaging data standards",
              "Volumes are handled in NIfTI-1 format with affine geometry preserved, the "
              "standard for research neuro- and body-imaging pipelines. Spacing and "
              "orientation are carried through preprocessing so that metrics are reported in "
              "the original patient geometry."],
             ["Evaluation standards",
              "Metrics follow the definitions used in the medical-segmentation literature "
              "(Dice, HD95, ASSD). Patient-level splitting and single-use of the held-out "
              "set follow standard practice for avoiding optimistic bias."],
             ["Reporting honesty",
              "Failures are reported alongside successes. The SwinUNETR failure, the "
              "confounded learning rate between the 2D and 3D groups, and the modest "
              "absolute accuracy are stated explicitly rather than omitted."],
             ["Societal considerations",
              "Fibroid burden is highest in South Asia [1]; a reproducible, low-cost "
              "measurement tool is of particular relevance in settings where radiologist "
              "time is scarce. Conversely, a model trained on a single-source dataset may "
              "not generalise across scanners or populations, and deploying one without "
              "external validation could produce systematically poorer care for "
              "under-represented groups. External validation is accordingly listed as "
              "required future work."],
             ["Environmental considerations",
              "Training was deliberately bounded. The slice-cache redesign described in "
              "Section 4.1.2 reduced data-loading cost by a factor of approximately 105, "
              "which cut total GPU time for the project substantially and thereby reduced "
              "the energy consumed by the experiments."],
             ["Academic integrity and AI use",
              "AI tools were used as permitted and every use is disclosed in Section 5.5 and "
              "logged in Appendix VII, together with the verification applied to each output."]],
            widths=[1.5, 4.4], size=10)

    R.section_h("3.5", "Project plan, work breakdown and task allocation")
    R.p("The work was planned across the fifteen-week semester in four phases: "
        "preparation and literature review, pipeline construction, model implementation and "
        "training, and evaluation with reporting. Figure 3.2 shows the schedule as executed.")
    R.figure(FIG + "fig3_2_plan.png",
             "Project plan as executed across the semester. Overlapping bars indicate work "
             "carried out in parallel by different team members.", width=5.9)
    R.table("Work breakdown and task allocation",
            ["Work package", "Principal owner", "Supporting", "Deliverable"],
            [["WP1 Literature review and problem definition", "Swarangi Tillu",
              "Soha Chand", "Chapter 2; comparison table"],
             ["WP2 Dataset acquisition, pairing and audit", "Lavanyansh Kain",
              "Swarangi Tillu", "266 verified pairs; splits.json"],
             ["WP3 Preprocessing and caching pipeline", "Lavanyansh Kain",
              "Soha Chand", "Preprocessing module; slice cache"],
             ["WP4 2D baseline and Attention U-Net", "Soha Chand", "Swarangi Tillu",
              "Two trained models; training logs"],
             ["WP5 2.5D U-Net design and training", "Soha Chand", "Lavanyansh Kain",
              "Trained model; anisotropy justification"],
             ["WP6 3D U-Net and SwinUNETR", "Lavanyansh Kain", "Soha Chand",
              "Two trained models; overfit gate record"],
             ["WP7 Evaluation protocol and metrics", "Swarangi Tillu", "Soha Chand",
              "Per-patient metrics table"],
             ["WP8 Statistical analysis and figures", "Soha Chand", "Swarangi Tillu",
              "Wilcoxon tests; Figures 4.1–4.3"],
             ["WP9 Failure analysis and diagnosis", "Swarangi Tillu", "Lavanyansh Kain",
              "Section 4.3.3 and 4.3.4"],
             ["WP10 Presentation, report and response to review", "Soha Chand",
              "All members", "Mid-term deck; this report"]],
            widths=[2.2, 1.2, 1.2, 1.3], size=10)

    R.summary("This chapter derived nine requirements from the stakeholder needs, weighed "
              "three design alternatives and selected the five-model controlled comparison "
              "for its interpretability, accepting lower absolute accuracy as the cost. It "
              "documented the preprocessing decisions that follow from the measured 13:1 "
              "anisotropy, the role of the small 3D U-Net as a convolutional control, the "
              "composite loss and the evaluation protocol, the standards and ethical "
              "constraints observed, and the division of work. The next chapter reports what "
              "the implementation produced.")
