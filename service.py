import bentoml
import numpy as np
import pandas as pd
from pydantic import BaseModel, Field, model_validator
from typing import Literal
from datetime import date

class BuildingInput(BaseModel):
    """ Données fournies par l'utilisateur"""
    # Type de bâtiment : valeur catégorielle lisible (-> OneHot reconstruit)
    # Literal restreint la valeur à un ensemble fermé de valeurs autorisées. L'utilisateur ne peut envoyer QUE l'une de ces chaînes exactes.
    building_type: Literal[
    "Campus",
    "Multifamily HR (10+)",
    "Multifamily LR (1-4)",
    "Multifamily MR (5-9)",
    "NonResidential",
    "Nonresidential COS",
    "Nonresidential WA",
    "SPS-District K-12",
    ]

    # bornage des valeurs. ge= (greater than or equal) et le= (less than or equal) restreignent les valeurs numériques à un intervalle valide. Les ... obligent à compléter cette valeur. source: https://pydantic.dev/docs/validation/latest/concepts/fields/#field-constraints
    # gt (greater than), lt (lower than) source: https://pydantic.dev/docs/validation/latest/api/pydantic/standard_library_types
    latitude: float = Field(..., ge=47.0, le=48.0, description="La latitude du bâtiment doit être dans la zone de Seattle.")
    longitude: float = Field(..., ge=-123.0, le=-122.0,description="La longitude du bâtiment doit être dans la zone de Seattle.")
    number_of_floors: int = Field(..., ge=1, le=200, description="Nombre d'étages occupables")
    number_of_buildings: int = Field(..., ge=1, le=100, description="Nombre de bâtiments sur la propriété")
    property_gfa_total: float = Field(..., gt=0, description="Surface totale brute incluant le parking (ft²)")
    property_gfa_parking: float = Field(default=0.0, ge=0, description="Surface totale brute du parking (ft²)")
    second_largest_use_gfa: float = Field(default=0.0, ge=0, description="Surface brute du 2e usage (ft²). Laisser vide si pas de 2e usage.")
    third_largest_use_gfa: float = Field(default=0.0, ge=0, description="Surface brute du 3e usage (ft²). Laisser vide si pas de 3e usage.")
    year_built: int = Field(..., ge=1800, le=date.today().year, description="Annee construction du bâtiment.")
    # Types d'énergie (booléens lisibles -> convertis en 0/1)
    uses_steam: bool = Field(..., description="Le bâtiment consomme-t-il de la vapeur de réseau ?")
    uses_electricity: bool = Field(..., description="Le bâtiment consomme-t-il de l'électricité ?")
    uses_natural_gas: bool = Field(..., description="Le bâtiment consomme-t-il du gaz naturel ?")

    # Usages encodés en label (SecondUse/ThirdUse étaient LabelEncoded)
    second_use: bool = Field(default=False, description="2e usage. Si oui, compléter la surface brute du 2e usage (ft²).")
    third_use: bool = Field(default=False, description="3e usage. Si oui, compléter la surface brute du 3e usage (ft²).")

    # District municipal (-> OneHot reconstruit)
    council_district_code: int = Field(..., ge=1, le=7, description="Préciser le numéro du district.")
    

    # Validations de cohérence métier
    # https://pydantic.dev/docs/validation/latest/concepts/validators/
    @model_validator(mode='after')
    def validate_surfaces(self):
        """
        La surface des parkings ne doit pas dépasser la surface totale.
        
        """ 
        if self.property_gfa_parking > self.property_gfa_total:
            raise ValueError("Le parking ne peut pas dépasser la surface totale.")
        return self

    @model_validator(mode='after')
    def validate_third_uses_require_secondary(self):
        """
        Un 3e usage ne peut exister sans un 2e usage.
        """
        if (self.third_largest_use_gfa !=0 and self.second_largest_use_gfa ==0):
            raise ValueError(
                "Un troisième usage ne peut pas exister sans un deuxième usage."
            )
        return self
 
    @model_validator(mode='after')
    def validate_at_least_one_energy_source(self):
        """
        Un bâtiment doit utiliser au moins une source d'énergie.
        """
        if not (self.uses_electricity or self.uses_natural_gas or self.uses_steam):
            raise ValueError(
                "Le bâtiment doit utiliser au moins une source d'énergie "
                "(electricity, natural_gas ou steam)."
            )
        return self

class PredictionResponse(BaseModel):
    emissions: list[float] = Field(..., description="Émissions totales de GES prédites (tonnes métriques)")
    consommations: list[float] = Field(..., description="Consommation totale d'énergie prédite (kBtu)")
    
@bentoml.service()
class PredictionEmissionConsommation:
    emission_regressor = bentoml.models.BentoModel("estimation_emissions_co2:zjwviuln72qmtnhq")
    consommation_regressor = bentoml.models.BentoModel("estimation_consommation_energie:zk5sh73n72fpbnhq")

    def __init__(self):
        self.emission = bentoml.sklearn.load_model(self.emission_regressor)
        self.consommation = bentoml.sklearn.load_model(self.consommation_regressor)

        # Récupération des features sauvegardées via custom_objects
        self.feature_names = self.emission_regressor.custom_objects["feature_names"]

    def features_process(self, BuildingInput) -> dict:
        """Reconstruit les 29 features encodées attendues par le modèle."""
        current_year = date.today().year
        row = {
            "Latitude": BuildingInput.latitude,
            "Longitude": BuildingInput.longitude,
            "NumberofFloors": BuildingInput.number_of_floors,
            "NumberofBuildings": BuildingInput.number_of_buildings,
            "PropertyGFATotal": BuildingInput.property_gfa_total,
            "PropertyGFAParking": BuildingInput.property_gfa_parking,
            "SecondLargestPropertyUseTypeGFA": BuildingInput.second_largest_use_gfa,
            "ThirdLargestPropertyUseTypeGFA": BuildingInput.third_largest_use_gfa,
            "FirstUse": 1, #Toujours 1, (validé par property_gfa_total > 0)
            "SecondUse": int(BuildingInput.second_use),
            "ThirdUse": int(BuildingInput.third_use),
            "SteamUse": int(BuildingInput.uses_steam),
            "ElectricityUse": int(BuildingInput.uses_electricity),
            "NaturalGasUse": int(BuildingInput.uses_natural_gas),
            "BuildingAge": current_year - BuildingInput.year_built,
        }
        # OneHot BuildingType 
        building_type_cols = [
            "BuildingType_Campus", "BuildingType_Multifamily HR (10+)",
            "BuildingType_Multifamily LR (1-4)", "BuildingType_Multifamily MR (5-9)",
            "BuildingType_NonResidential", "BuildingType_Nonresidential COS",
            "BuildingType_Nonresidential WA", "BuildingType_SPS-District K-12"
        ]
        for col in building_type_cols:
            row[col] = 1 if col == f"BuildingType_{BuildingInput.building_type}" else 0

        # OneHot CouncilDistrictCode (district 1 = référence, donc absent)
        for code in range(2, 8):
            row[f"CouncilDistrictCode_{code}"] = int(BuildingInput.council_district_code == code)

        # Réordonner STRICTEMENT selon l'ordre vu à l'entraînement
        result = {}
        for feat in self.feature_names:
            result[feat] = row.get(feat, 0) # prend la valeur 0 si dans row il n'y a pas le feat
        return result
        
    @bentoml.api
    def predict(self,batiments: list[BuildingInput]) -> PredictionResponse:

        rows = [self.features_process(batiment) for batiment in batiments]
        # DataFrame ordonné -> garantit l'ordre des colonnes
        X = pd.DataFrame(rows, columns=self.feature_names)
        
        predicted_emission = self.emission.predict(X)
        predicted_consommation = self.consommation.predict(X)
        return PredictionResponse(emissions=np.asarray(predicted_emission).tolist(),
                                  consommations=np.asarray(predicted_consommation).tolist())
    