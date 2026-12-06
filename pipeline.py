from eelbrain.pipeline import *


ROOT = '~/Data/Appleseed'

# Parcellations
LATERAL_TEMPORAL = ('transversetemporal', 'superiortemporal', 'bankssts', 'middletemporal', 'inferiortemporal', 'temporalpole')
IFG = ('parsopercularis', 'parsorbitalis', 'parstriangularis')
MFG = ('caudalmiddlefrontal', 'rostralmiddlefrontal')
LATERAL_FRONTAL = ('caudalmiddlefrontal', 'frontalpole', 'parsopercularis', 'parsorbitalis', 'parstriangularis', 'precentral', 'rostralmiddlefrontal', 'superiorfrontal')
LATERAL_PARIETAL = ('postcentral', 'inferiorparietal', 'superiorparietal', 'supramarginal')
OTHER_MEDIAL = ('cuneus', 'lateralorbitofrontal', 'medialorbitofrontal', 'paracentral', 'precuneus', 'fusiform')
FTP_LATERAL = LATERAL_FRONTAL + LATERAL_TEMPORAL + LATERAL_PARIETAL + OTHER_MEDIAL
# Occipital lobe complementary with FTP:
OCCIPITAL = ('lateraloccipital', 'pericalcarine', 'lingual')


class Appleseed(Pipeline):

    # Default values for the Pipeline state (https://eelbrain.readthedocs.io/en/latest/pipeline/introduction.html#state-parameters)
    defaults = {
        'task': 'Appleseed',
        'raw': 'ica-20',
        'rej': '',
        'cov': 'emptyroom',
        'inv': 'fixed-6-MNE-0',
    }

    # Group 'all' is always available. Here we define an additional group based on `participants.tsv`:
    groups = {
        'righthanders': Group("hand == 'R'"),
    }

    # Preprocessing pipeline (https://eelbrain.readthedocs.io/en/latest/pipeline/preprocessing.html#raw-pipeline)
    raw = {
        'raw': RawSource(connectivity='auto'),
        'tsss': RawMaxwell('raw', st_duration=10., ignore_ref=True, st_correlation=.9, st_only=True),
        '1-40': RawFilter('tsss', 1, 40, cache=False),
        'ica': RawICA('1-40', 'Appleseed', n_components=0.99, cache=False),
        'ica-20': RawFilter('ica', None, 20),
    }

    # Since stimulus names are numbers, make sure they are nevertheless read as categorical variable
    event_factors = 'stimulus'

    # Define anatomical areas for estimating TRFs on areas less than the whole brain
    parcs = {
        'superiortemporal': SubParc('aparc', ('superiortemporal', 'transversetemporal')),
        'lateraltemporal': SubParc('aparc', LATERAL_TEMPORAL, views='lateral'),
        'ftp': SubParc('aparc', FTP_LATERAL),
    }

    # Define the epochs (data segments) that are used for an analysis (https://eelbrain.readthedocs.io/en/latest/pipeline/preprocessing.html#epochs)
    epochs = {
        # The main epoch contains all trials ('onset' marks story segment onsets)
        'story': PrimaryEpoch('Appleseed', "trial_type == 'onset'", tmin=0, tmax='duration', samplingrate=100),
        # Include only the first story segment
        'seg1': SecondaryEpoch('story', "stimulus == '1'"),
        # Include segments 1 and 2
        'seg1-2': SecondaryEpoch('story', "stimulus.isin(('1', '2'))"),
    }

    # How the Pipeline will read predictors for TRF models (https://eelbrain.readthedocs.io/en/latest/pipeline/trf.html)
    predictors = {
        'gammatone': UTSPredictor(resample='bin'),
    }

    # Configure TRF estimation methods
    estimators = {
        'boosting': Boosting(selective_stopping=1),
        'boosting-walk': Boosting(selective_stopping=1, split='within-case', partitions=2, scheme='walk-forward', validate=0.1, test=0),
        'boosting-5fold': Boosting(selective_stopping=1, split='case', partitions=5, scheme='k-fold', validate=1, test=0),
        'ncrf': NCRF(),
        'ncrf-3': NCRF(partitions=3, split='time', scheme='k-fold'),
    }
