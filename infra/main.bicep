targetScope = 'subscription'

param location string
param namePrefix string
param tags object

var resourceGroupName = '${namePrefix}-rg'
var acrName = toLower('${namePrefix}${uniqueString(subscription().subscriptionId)}')

resource rg 'Microsoft.Resources/resourceGroups@2024-11-01' = {
  name: resourceGroupName
  location: location
  tags: tags
}

module acr 'modules/acr.bicep' = {
  name: 'acr'
  scope: rg
  params: {
    name: acrName
    location: location
    tags: tags
  }
}

output loginServer string = acr.outputs.loginServer
