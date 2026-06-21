import bentoml
import numpy as np
from pydantic import BaseModel

class PredictionResponse(BaseModel):
    emissions: list[float]
    consommations: list[float]
    
@bentoml.service()
class PredictionEmissionConsommation:
    emission_regressor = bentoml.models.get("estimation_emissions_co2_v2:4ivnls3nrwf6eaav")
    consommation_regressor = bentoml.models.get("estimation_consommation_energie_v2:4kggb5tnrwekaaav")

    def __init__(self):
        self.emission = bentoml.sklearn.load_model(self.emission_regressor)
        self.consommation = bentoml.sklearn.load_model(self.consommation_regressor)

    @bentoml.api
    def predict(self,donnees:list[list[float]]) -> PredictionResponse:
        predicted_emission = self.emission.predict(donnees)
        predicted_consommation = self.consommation.predict(donnees)
        return PredictionResponse(emissions=predicted_emission.tolist(), consommations=predicted_consommation.tolist())
    