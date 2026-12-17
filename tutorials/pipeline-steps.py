import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Pipeline Steps
    This notebook illustrates the steps and intermediate results the pipeline goes through for a boosting based TRF analysis.
    Note that when doing the analysis, you never need to invoke intermediate steps explicitly, but it can be helpful to inspect intermediate results.
    """)


@app.cell
def _():
    import eelbrain as ee
    import marimo as mo
    from matplotlib import pyplot


    # Shared parameters for TRF analysis
    TRF_PARAMS = dict(raw='ica-20', epoch='seg1', samplingrate=100, src='ico-4', inv='fixed-6-MNE', parc='ftp', filter_x='continuous', estimator='boosting')

    # Load the pipeline
    pipeline = ee.load_pipeline('..')  # set log_level='debug' to see more of what's going on behind the scene
    return TRF_PARAMS, ee, mo, pipeline, pyplot


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Preprocessing

    `Pipeline.raw` defines different preprocessing steps.
    Continuous recordings can be loaded with preprocessing applied.
    Here we crop the data to make loading faster:
    """)


@app.cell
def _(pipeline):
    raw_tsss = pipeline.load_raw(raw='tsss', ndvar=True, tstop=10)
    return (raw_tsss,)


@app.cell
def _(ee, raw_tsss):
    # Add interactive=True to explore the data in real-time
    ee.plot.TopoButterfly(raw_tsss, h=2, w=10, t=6.150)


@app.cell
def _(ee, pipeline):
    # Show the effect of ICA removing that eye-blink
    raw_ica = pipeline.load_raw(raw='ica-20', ndvar=True, tstop=10)
    ee.plot.TopoButterfly(raw_ica, h=2, w=10, t=6.150, vmax=5e-12)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Events
    """)


@app.cell
def _(pipeline):
    # Show all events; labels come from the BIDS dataset
    pipeline.load_events()


@app.cell
def _(pipeline):
    # The events actually used for an analysis depend on the `Pipeline.epochs` setting:
    pipeline.load_selected_events(epoch='story')


@app.cell
def _(pipeline):
    pipeline.load_selected_events(epoch='seg1')


@app.cell
def _(pipeline):
    # We can reprodue the event selection that the epochs apply (the `sel` argument from the `Pipeline.epochs` entries):
    events = pipeline.load_events()
    events
    return (events,)


@app.cell
def _(events):
    events_story = events.sub("trial_type == 'onset'")
    events_story
    return (events_story,)


@app.cell
def _(events_story):
    events_seg1 = events_story.sub("stimulus == '1'")
    events_seg1


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Data epochs

    This just loads data in sensor space. To explore source localized data, set the `inv` argument.
    """)


@app.cell
def _(pipeline):
    # Load the events, with data epochs added (inv='' to disable source localization)
    epochs = pipeline.load_epochs(epoch='seg1', raw='ica-20', samplingrate=100, inv='')
    # Note: the bottom of the table indicates presence of the `mag` variables
    epochs
    return (epochs,)


@app.cell
def _(epochs):
    # The MEG data
    epochs['mag']


@app.cell
def _(ee, epochs):
    ee.plot.TopoButterfly('mag', data=epochs, h=2, w=10, t=10)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Predictors
    Load predictors aligned to the same data.
    The pattern for naming predictors is `<stimulus>~<predictor>`, i.e., we are loading the `gammatone-1` predictor for trial `1`:
    """)


@app.cell
def _(ee, pipeline):
    x = pipeline.load_predictor('1~gammatone-on-1', tstep=0.01, filter_x=True)
    ee.plot.UTS(x, h=2, w=10, xlim=10)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # TRFs
    A `TRFJob` can be used to verify exactly the argeumtns that would be used for a TRF fit:
    """)


@app.cell
def _(TRF_PARAMS, pipeline):
    job = pipeline.load_trf_job('gammatone-on-1', **TRF_PARAMS)
    job
    return (job,)


@app.cell
def _(job):
    job.y


@app.cell
def _(job):
    job.xs


@app.cell
def _(ee, job, pyplot):
    # Plot y and x on a shared time axis
    fig, axes = pyplot.subplots(2, sharex=True, figsize=(10, 4))
    ee.plot.Butterfly(job.y.sub(time=(0, 10)), axes=axes[0], xlabel=False)
    ee.plot.UTS(job.xs[0].sub(time=(0, 10)), axes=axes[1])


@app.cell
def _(TRF_PARAMS, ee, pipeline):
    # Load a single TRF
    trf = pipeline.load_trf('gammatone-on-1', **TRF_PARAMS)
    ee.plot.brain.butterfly(trf.h, t=0.070, interactive=True)


@app.cell
def _(TRF_PARAMS, pipeline):
    # Load group level TRFs
    trfs = pipeline.load_trfs('all', 'gammatone-on-1', **TRF_PARAMS)
    trfs
    return (trfs,)


@app.cell
def _(ee, trfs):
    # Plot the TRF averaged across subjects
    ee.plot.brain.butterfly(trfs['gammatone_on_1'], t=0.080)


@app.cell
def _(TRF_PARAMS, pipeline):
    # Directly test the predictive power of the model
    pipeline.show_model_test('gammatone-on-1 > 0', smooth=0.005, **TRF_PARAMS)


if __name__ == "__main__":
    app.run()
