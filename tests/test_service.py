from identitybook import config, service


def example_spec(colour_state: str = "draft", motif_state: str = "draft") -> config.IdentitySpec:
    return config.IdentitySpec(
        identity=config.Identity(
            title="Example visual identity",
            project="Example Artist",
            narrative="Fictional identity narrative for local review only.",
            requirements_basis="Fictional art-direction declarations, not a live brand audit.",
        ),
        colours=(
            config.Colour(
                position=1,
                id="ink",
                role="Primary background",
                hex="#191817",
                usage="Fictional base field.",
                state="locked",
            ),
            config.Colour(
                position=2,
                id="signal",
                role="Primary accent",
                hex="#A07850",
                usage="Fictional restrained accent.",
                state=colour_state,
            ),
        ),
        type_roles=(
            config.TypeRole(
                position=1,
                id="display",
                role="Display text",
                font_families=("Example Display", "Arial", "sans-serif"),
                usage="Fictional title treatment.",
                state="locked",
            ),
        ),
        motifs=(
            config.Motif(
                position=1,
                id="grain",
                label="Fine grain",
                guidance="Fictional texture direction.",
                state=motif_state,
            ),
        ),
    )


def test_lists_exact_draft_identity_components_for_human_review() -> None:
    assessment = service.assess(example_spec())

    assert assessment.status == "incomplete"
    assert assessment.unresolved_ids == ("colour:signal", "motif:grain")
    assert assessment.component_count == 4


def test_all_locked_tokens_are_declared_but_not_independently_validated() -> None:
    assessment = service.assess(example_spec(colour_state="locked", motif_state="locked"))

    assert assessment.status == "declared"
    assert assessment.unresolved_ids == ()
